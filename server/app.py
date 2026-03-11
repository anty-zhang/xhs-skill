#!/usr/bin/env python3
"""
小红书登录服务 - Flask Web Server
提供Web界面扫码登录，保存登录态供Openclaw复用
"""

import os
import json
import time
import base64
import subprocess
from pathlib import Path
from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# 配置
PROFILE_NAME = os.getenv('XHS_PROFILE_NAME', 'xiaohongshu')
OPENCLAW_BROWSER_PROFILES = Path.home() / '.config' / 'openclaw' / 'browser-profiles'
PROFILE_PATH = OPENCLAW_BROWSER_PROFILES / PROFILE_NAME
QR_SCREENSHOT_PATH = Path('/tmp') / 'xhs-qrcode.png'
LOGIN_STATE_FILE = Path('/tmp') / 'xhs-login-state.json'

# 全局状态
login_state = {
    'status': 'idle',  # idle, loading, waiting_scan, logged_in, error
    'message': '',
    'profile_path': str(PROFILE_PATH),
    'last_check': None,
    'account_info': {}
}


def run_browser_automation(profile_name: str, screenshot_path: Path) -> dict:
    """使用浏览器自动化打开登录页并截图"""
    try:
        print(f"[DEBUG] 启动浏览器自动化")
        print(f"[DEBUG] Profile: {profile_name}")
        print(f"[DEBUG] 截图路径: {screenshot_path}")

        # 方法1: 尝试使用内置浏览器（CDP模式）
        print("[INFO] 尝试使用内置浏览器模式...")

        # 检查是否已有浏览器在运行
        # 如果有，先停止
        try:
            subprocess.run(['openclaw', 'browser', 'stop'],
                         capture_output=True, timeout=5)
        except:
            pass

        # 启动内置浏览器（不使用 Chrome 扩展）
        start_result = subprocess.run(
            ['openclaw', 'browser', 'start', '--headless', '--profile', profile_name],
            capture_output=True,
            timeout=30,
            text=True
        )

        print(f"[DEBUG] 浏览器启动返回码: {start_result.returncode}")
        if start_result.stdout:
            print(f"[DEBUG] stdout: {start_result.stdout[:200]}")
        if start_result.stderr:
            print(f"[DEBUG] stderr: {start_result.stderr[:200]}")

        # 等待浏览器启动
        import time
        time.sleep(3)

        # 打开页面
        print("[INFO] 打开小红书登录页...")
        nav_result = subprocess.run(
            ['openclaw', 'browser', 'navigate', 'https://creator.xiaohongshu.com'],
            capture_output=True,
            timeout=30,
            text=True
        )

        print(f"[DEBUG] 导航返回码: {nav_result.returncode}")
        if nav_result.stderr:
            print(f"[DEBUG] 导航错误: {nav_result.stderr[:200]}")

        if nav_result.returncode != 0:
            # 如果导航失败，可能是需要手动模式
            print("[WARN] 自动模式失败，尝试手动模式...")
            return {
                'success': False,
                'error': '需要手动登录模式。请使用 Chrome 扩展方式。',
                'need_manual': True
            }

        # 等待页面加载
        time.sleep(5)

        # 截图
        print("[INFO] 截图...")
        screenshot_result = subprocess.run(
            ['openclaw', 'browser', 'snapshot', '--output', str(screenshot_path)],
            capture_output=True,
            timeout=30,
            text=True
        )

        print(f"[DEBUG] 截图返回码: {screenshot_result.returncode}")

        # 检查截图是否生成
        if screenshot_path.exists():
            print(f"[SUCCESS] 截图已生成: {screenshot_path}")
            return {'success': True, 'message': '截图成功'}
        else:
            print(f"[ERROR] 截图文件未生成")
            return {'success': False, 'error': '截图文件未生成'}

    except subprocess.TimeoutExpired as e:
        error_msg = f'操作超时: {e}'
        print(f"[ERROR] {error_msg}")
        return {'success': False, 'error': error_msg}
    except Exception as e:
        error_msg = f"浏览器自动化失败: {type(e).__name__}: {str(e)}"
        print(f"[ERROR] {error_msg}")
        import traceback
        traceback.print_exc()
        return {'success': False, 'error': error_msg}


def save_login_state():
    """保存登录状态到文件"""
    try:
        with open(LOGIN_STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(login_state, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Failed to save login state: {e}")


def load_login_state():
    """加载登录状态"""
    global login_state
    try:
        if LOGIN_STATE_FILE.exists():
            with open(LOGIN_STATE_FILE, 'r', encoding='utf-8') as f:
                saved_state = json.load(f)
                login_state.update(saved_state)
    except Exception as e:
        print(f"Failed to load login state: {e}")


@app.route('/')
def index():
    """首页 - 登录界面"""
    return render_template('index.html', profile_name=PROFILE_NAME)


@app.route('/api/status')
def get_status():
    """获取当前登录状态"""
    return jsonify(login_state)


@app.route('/api/start-login', methods=['POST'])
def start_login():
    """启动登录流程"""
    global login_state

    try:
        print("[INFO] 收到登录请求")

        login_state['status'] = 'loading'
        login_state['message'] = '正在打开小红书登录页...'
        save_login_state()

        # 执行浏览器启动命令
        command = f"""
请执行以下操作:
1. 使用 profile={PROFILE_NAME} 启动浏览器
2. 打开 https://creator.xiaohongshu.com
3. 等待3秒让页面加载完成
4. 截取整个页面并保存到 {QR_SCREENSHOT_PATH}
5. 回复 "DONE"
"""

        print(f"[INFO] 准备执行命令，Profile: {PROFILE_NAME}")
        print(f"[INFO] 截图路径: {QR_SCREENSHOT_PATH}")

        # 使用浏览器自动化（不依赖 chat 命令）
        result = run_browser_automation(PROFILE_NAME, QR_SCREENSHOT_PATH)

        print(f"[INFO] 命令执行结果: success={result.get('success')}")

        if result.get('success') and QR_SCREENSHOT_PATH.exists():
            print(f"[SUCCESS] 二维码生成成功")
            login_state['status'] = 'waiting_scan'
            login_state['message'] = '请使用小红书APP扫描二维码'
            login_state['last_check'] = time.time()
            save_login_state()
            return jsonify({'success': True, 'message': '二维码已生成'})
        else:
            error_detail = result.get('error', result.get('stderr', 'Unknown error'))
            print(f"[ERROR] 登录失败: {error_detail}")
            login_state['status'] = 'error'
            login_state['message'] = f"打开登录页失败"
            save_login_state()
            return jsonify({
                'success': False,
                'error': error_detail,
                'stdout': result.get('stdout', ''),
                'stderr': result.get('stderr', '')
            }), 500

    except Exception as e:
        print(f"[EXCEPTION] start_login 异常: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': f'服务器异常: {str(e)}'}), 500


@app.route('/api/qrcode')
def get_qrcode():
    """获取二维码图片"""
    if QR_SCREENSHOT_PATH.exists():
        return send_file(QR_SCREENSHOT_PATH, mimetype='image/png')
    else:
        return jsonify({'error': 'QR code not found'}), 404


@app.route('/api/check-login', methods=['POST'])
def check_login():
    """检查是否已完成登录"""
    global login_state

    try:
        print("[INFO] 检查登录状态")

        # 简化版本：通过检查 Profile 中的 Cookies 文件判断
        profile_cookies = PROFILE_PATH / 'Default' / 'Cookies'
        profile_local_storage = PROFILE_PATH / 'Default' / 'Local Storage'

        if profile_cookies.exists() or profile_local_storage.exists():
            print("[INFO] 检测到登录数据")

            # 假设已登录（实际应该解析 Cookies 确认）
            account_name = "小红书用户"  # 简化版本

            login_state['status'] = 'logged_in'
            login_state['message'] = f'登录成功! 账号: {account_name}'
            login_state['account_info'] = {
                'name': account_name,
                'login_time': time.time()
            }
            login_state['last_check'] = time.time()
            save_login_state()

            return jsonify({
                'success': True,
                'logged_in': True,
                'account_name': account_name
            })
        else:
            print("[INFO] 未检测到登录数据，继续等待")
            login_state['last_check'] = time.time()
            save_login_state()
            return jsonify({
                'success': True,
                'logged_in': False,
                'message': '请继续扫码'
            })

    except Exception as e:
        print(f"[ERROR] 检查登录异常: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/profile-info')
def get_profile_info():
    """获取Profile信息"""
    profile_exists = PROFILE_PATH.exists()

    info = {
        'profile_name': PROFILE_NAME,
        'profile_path': str(PROFILE_PATH),
        'profile_exists': profile_exists,
        'login_state': login_state
    }

    if profile_exists:
        # 获取Profile大小
        try:
            size = sum(f.stat().st_size for f in PROFILE_PATH.rglob('*') if f.is_file())
            info['profile_size_mb'] = round(size / 1024 / 1024, 2)
        except Exception as e:
            info['profile_size_mb'] = 'Unknown'

    return jsonify(info)


@app.route('/api/reset', methods=['POST'])
def reset_login():
    """重置登录状态（不删除Profile）"""
    global login_state

    login_state = {
        'status': 'idle',
        'message': '已重置，可以重新登录',
        'profile_path': str(PROFILE_PATH),
        'last_check': None,
        'account_info': {}
    }

    # 删除二维码截图
    if QR_SCREENSHOT_PATH.exists():
        QR_SCREENSHOT_PATH.unlink()

    save_login_state()
    return jsonify({'success': True, 'message': 'Reset successful'})


@app.route('/health')
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': time.time(),
        'profile_path': str(PROFILE_PATH),
        'openclaw_installed': subprocess.run(['which', 'openclaw'], capture_output=True).returncode == 0
    })


if __name__ == '__main__':
    # 加载之前的登录状态
    load_login_state()

    # 创建必要的目录
    OPENCLAW_BROWSER_PROFILES.mkdir(parents=True, exist_ok=True)

    print(f"=== 小红书登录服务 ===")
    print(f"Profile名称: {PROFILE_NAME}")
    print(f"Profile路径: {PROFILE_PATH}")
    print(f"服务端口: 5000")
    print(f"访问地址: http://localhost:5000")
    print("=" * 50)

    # 开发环境启动
    app.run(host='0.0.0.0', port=5000, debug=True)
