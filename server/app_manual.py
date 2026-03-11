#!/usr/bin/env python3
"""
简化版登录服务 - 不依赖浏览器自动化
用户手动在浏览器打开登录页，服务只提供指引
"""

import os
import json
import time
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# 配置
PROFILE_NAME = os.getenv('XHS_PROFILE_NAME', 'xiaohongshu')
PROFILE_PATH = Path.home() / '.config' / 'openclaw' / 'browser-profiles' / PROFILE_NAME
LOGIN_STATE_FILE = Path('/tmp') / 'xhs-login-state.json'

# 全局状态
login_state = {
    'status': 'idle',
    'message': '',
    'profile_path': str(PROFILE_PATH),
    'last_check': None,
    'account_info': {}
}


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
    """首页 - 手动登录指引"""
    return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>小红书登录 - 手动模式</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .container {{
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            max-width: 600px;
            width: 100%;
            padding: 40px;
        }}
        h1 {{
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }}
        .step {{
            background: #f7f9fc;
            border-left: 4px solid #667eea;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 8px;
        }}
        .step-title {{
            font-weight: 600;
            color: #667eea;
            margin-bottom: 10px;
        }}
        .code {{
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 8px;
            font-family: 'Courier New', monospace;
            font-size: 14px;
            overflow-x: auto;
            margin-top: 10px;
        }}
        .info {{
            background: #fffbeb;
            border: 1px solid #fbbf24;
            border-radius: 8px;
            padding: 15px;
            margin-top: 20px;
        }}
        .success {{
            background: #f0fdf4;
            border: 1px solid #10b981;
            padding: 20px;
            border-radius: 8px;
            margin-top: 20px;
            text-align: center;
        }}
        .profile-path {{
            font-size: 12px;
            color: #666;
            margin-top: 20px;
            padding: 10px;
            background: #f9fafb;
            border-radius: 8px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🦞 小红书登录 - 手动模式</h1>

        <div class="step">
            <div class="step-title">步骤 1: 打开终端，启动 Openclaw 浏览器</div>
            <div class="code">openclaw browser start --profile {PROFILE_NAME}</div>
        </div>

        <div class="step">
            <div class="step-title">步骤 2: 在浏览器中打开小红书创作者后台</div>
            <div class="code">https://creator.xiaohongshu.com</div>
            <p style="margin-top: 10px; color: #666;">或者运行命令:</p>
            <div class="code">openclaw browser navigate https://creator.xiaohongshu.com</div>
        </div>

        <div class="step">
            <div class="step-title">步骤 3: 扫码登录</div>
            <p>在打开的浏览器页面中，使用小红书 APP 扫描二维码完成登录</p>
        </div>

        <div class="step">
            <div class="step-title">步骤 4: 验证登录</div>
            <p>登录成功后，检查以下目录是否有登录数据：</p>
            <div class="code">{PROFILE_PATH}</div>
        </div>

        <div class="info">
            <strong>⚠️ 注意:</strong> 登录完成后，<strong>不要关闭浏览器</strong>。
            登录态会自动保存到 Profile 目录，后续 Openclaw Skill 会自动复用。
        </div>

        <div class="success">
            <h3>✅ 完成登录后</h3>
            <p>可以直接使用 Openclaw Skill 发布内容：</p>
            <div class="code" style="text-align: left; margin-top: 10px;">
                openclaw chat<br>
                <br>
                # 然后输入:<br>
                帮我发布一篇小红书笔记
            </div>
        </div>

        <div class="profile-path">
            <strong>Profile 路径:</strong> {PROFILE_PATH}<br>
            <strong>Profile 名称:</strong> {PROFILE_NAME}
        </div>
    </div>
</body>
</html>
"""


@app.route('/api/status')
def get_status():
    """获取当前登录状态"""
    # 检查 Profile 是否存在
    if PROFILE_PATH.exists():
        profile_cookies = PROFILE_PATH / 'Default' / 'Cookies'
        if profile_cookies.exists():
            login_state['status'] = 'logged_in'
            login_state['message'] = 'Profile 已创建，登录数据存在'
        else:
            login_state['status'] = 'profile_created'
            login_state['message'] = 'Profile 已创建，等待登录'
    else:
        login_state['status'] = 'idle'
        login_state['message'] = 'Profile 未创建'

    return jsonify(login_state)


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


@app.route('/health')
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'healthy',
        'timestamp': time.time(),
        'profile_path': str(PROFILE_PATH),
        'mode': 'manual'
    })


if __name__ == '__main__':
    # 加载之前的登录状态
    load_login_state()

    # 创建必要的目录
    PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)

    print(f"=== 小红书登录服务 (手动模式) ===")
    print(f"Profile名称: {PROFILE_NAME}")
    print(f"Profile路径: {PROFILE_PATH}")
    print(f"服务端口: 5000")
    print(f"访问地址: http://localhost:5000")
    print("=" * 50)

    # 开发环境启动
    app.run(host='0.0.0.0', port=5000, debug=True)
