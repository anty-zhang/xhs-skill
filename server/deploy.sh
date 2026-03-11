#!/bin/bash
# 快速部署脚本

set -e

echo "=== 小红书登录服务 - 快速部署 ==="
echo ""

# 检查依赖
check_dependencies() {
    echo "[1/7] 检查依赖..."

    if ! command -v python3 &> /dev/null; then
        echo "❌ Python3 未安装"
        exit 1
    fi

    if ! command -v nginx &> /dev/null; then
        echo "⚠️  Nginx 未安装，请先安装: sudo apt install nginx"
    fi

    if ! command -v openclaw &> /dev/null; then
        echo "⚠️  Openclaw 未安装，请先安装: npm install -g openclaw"
        exit 1
    fi

    echo "✅ 依赖检查完成"
}

# 安装 Python 依赖
install_python_deps() {
    echo ""
    echo "[2/7] 安装 Python 依赖..."

    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi

    source venv/bin/activate
    pip install -r requirements.txt

    echo "✅ Python 依赖安装完成"
}

# 配置环境变量
setup_env() {
    echo ""
    echo "[3/7] 配置环境变量..."

    if [ ! -f ".env" ]; then
        cp .env.example .env
        echo "✅ 已创建 .env 文件"
    else
        echo "ℹ️  .env 文件已存在，跳过"
    fi
}

# 创建日志目录
create_log_dirs() {
    echo ""
    echo "[4/7] 创建日志目录..."

    sudo mkdir -p /var/log/xhs-login
    sudo chown $USER:$USER /var/log/xhs-login

    echo "✅ 日志目录创建完成"
}

# 测试服务
test_service() {
    echo ""
    echo "[5/7] 测试服务..."

    source venv/bin/activate
    timeout 10 python app.py &
    sleep 5

    if curl -s http://localhost:5000/health > /dev/null; then
        echo "✅ 服务测试通过"
        pkill -f "python app.py" || true
    else
        echo "❌ 服务测试失败"
        pkill -f "python app.py" || true
        exit 1
    fi
}

# 安装 Systemd 服务
install_systemd() {
    echo ""
    echo "[6/7] 安装 Systemd 服务..."

    # 替换用户名和路径
    CURRENT_USER=$(whoami)
    CURRENT_DIR=$(pwd)

    sed -e "s|your-username|$CURRENT_USER|g" \
        -e "s|/path/to/xiaohongshu-ops-skill/server|$CURRENT_DIR|g" \
        xhs-login.service > /tmp/xhs-login.service

    sudo cp /tmp/xhs-login.service /etc/systemd/system/
    sudo systemctl daemon-reload

    echo "✅ Systemd 服务安装完成"
    echo ""
    echo "启动服务:"
    echo "  sudo systemctl start xhs-login"
    echo "  sudo systemctl enable xhs-login"
}

# 配置 Nginx
setup_nginx() {
    echo ""
    echo "[7/7] 配置 Nginx..."

    if command -v nginx &> /dev/null; then
        echo "请手动配置 Nginx:"
        echo "  1. 编辑 nginx.conf，修改域名"
        echo "  2. sudo cp nginx.conf /etc/nginx/sites-available/xhs-login"
        echo "  3. sudo ln -s /etc/nginx/sites-available/xhs-login /etc/nginx/sites-enabled/"
        echo "  4. sudo nginx -t"
        echo "  5. sudo systemctl restart nginx"
    else
        echo "⚠️  Nginx 未安装，跳过配置"
    fi
}

# 主流程
main() {
    check_dependencies
    install_python_deps
    setup_env
    create_log_dirs
    test_service
    install_systemd
    setup_nginx

    echo ""
    echo "=== 部署完成! ==="
    echo ""
    echo "下一步:"
    echo "  1. 启动服务: sudo systemctl start xhs-login"
    echo "  2. 查看状态: sudo systemctl status xhs-login"
    echo "  3. 查看日志: sudo journalctl -u xhs-login -f"
    echo "  4. 访问: http://localhost:5000"
    echo ""
    echo "详细文档: DEPLOYMENT.md"
}

main
