#!/bin/bash
# 小红书登录服务 - 快速修复脚本

echo "=================================="
echo "  小红书登录服务 - 快速修复"
echo "=================================="
echo ""

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 1. 检查并修复 Openclaw PATH
echo "[1/6] 检查 Openclaw..."
if command -v openclaw &> /dev/null; then
    OPENCLAW_PATH=$(which openclaw)
    OPENCLAW_DIR=$(dirname "$OPENCLAW_PATH")
    echo -e "${GREEN}✓${NC} Openclaw 已安装: $OPENCLAW_PATH"
else
    echo -e "${RED}✗${NC} Openclaw 未找到"
    echo "尝试加载 nvm..."

    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
    nvm use --lts 2>/dev/null || true

    if command -v openclaw &> /dev/null; then
        OPENCLAW_PATH=$(which openclaw)
        OPENCLAW_DIR=$(dirname "$OPENCLAW_PATH")
        echo -e "${GREEN}✓${NC} Openclaw 找到: $OPENCLAW_PATH"
    else
        echo -e "${RED}✗${NC} 无法找到 Openclaw，请先安装"
        exit 1
    fi
fi
echo ""

# 2. 修复虚拟环境
echo "[2/6] 检查 Python 虚拟环境..."
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

source venv/bin/activate

# 3. 重新安装依赖
echo "[3/6] 安装/更新 Python 依赖..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo -e "${GREEN}✓${NC} 依赖安装完成"
echo ""

# 4. 创建必要目录
echo "[4/6] 创建必要目录..."

# 日志目录
if [ ! -d "/var/log/xhs-login" ]; then
    sudo mkdir -p /var/log/xhs-login
    sudo chown $USER:$USER /var/log/xhs-login
    echo -e "${GREEN}✓${NC} 创建日志目录"
else
    echo -e "${GREEN}✓${NC} 日志目录已存在"
fi

# 临时目录
if [ ! -d "/tmp/openclaw" ]; then
    sudo mkdir -p /tmp/openclaw
    sudo chown $USER:$USER /tmp/openclaw
    echo -e "${GREEN}✓${NC} 创建临时目录"
else
    echo -e "${GREEN}✓${NC} 临时目录已存在"
fi

# Profile 目录
PROFILE_DIR="$HOME/.config/openclaw/browser-profiles/xiaohongshu"
if [ ! -d "$PROFILE_DIR" ]; then
    mkdir -p "$PROFILE_DIR"
    echo -e "${GREEN}✓${NC} 创建 Profile 目录"
else
    echo -e "${GREEN}✓${NC} Profile 目录已存在"
fi
echo ""

# 5. 更新 Systemd 服务文件
echo "[5/6] 更新 Systemd 服务..."
if [ -f "xhs-login.service" ]; then
    # 创建临时服务文件
    TEMP_SERVICE="/tmp/xhs-login.service.tmp"

    # 获取当前用户
    CURRENT_USER=$(whoami)
    CURRENT_DIR=$(pwd)

    # 获取 Python venv 路径
    VENV_PYTHON="$CURRENT_DIR/venv/bin/python"

    # 构建完整 PATH
    FULL_PATH="$OPENCLAW_DIR:$HOME/.nvm/versions/node/$(node --version)/bin:/usr/local/bin:/usr/bin:/bin"

    # 生成新的服务文件
    cat > "$TEMP_SERVICE" << EOF
[Unit]
Description=XHS Login Service
After=network.target

[Service]
Type=simple
User=$CURRENT_USER
Group=$CURRENT_USER
WorkingDirectory=$CURRENT_DIR
Environment="PATH=$FULL_PATH"
Environment="XHS_PROFILE_NAME=xiaohongshu"
Environment="NVM_DIR=$HOME/.nvm"

ExecStart=$VENV_PYTHON $CURRENT_DIR/app.py

Restart=always
RestartSec=10

StandardOutput=append:/var/log/xhs-login/service.log
StandardError=append:/var/log/xhs-login/service-error.log

[Install]
WantedBy=multi-user.target
EOF

    # 安装服务文件
    sudo cp "$TEMP_SERVICE" /etc/systemd/system/xhs-login.service
    sudo systemctl daemon-reload

    echo -e "${GREEN}✓${NC} 服务文件已更新"
    echo "   PATH: $FULL_PATH"
else
    echo -e "${YELLOW}!${NC} 服务文件不存在，跳过"
fi
echo ""

# 6. 测试启动
echo "[6/6] 测试服务..."
echo "测试手动启动 (5秒)..."

# 后台启动测试
timeout 5 python app.py &> /tmp/xhs-test.log &
TEST_PID=$!

sleep 3

# 检查是否启动成功
if curl -s http://localhost:5000/health &> /dev/null; then
    echo -e "${GREEN}✓${NC} 服务启动成功"
    kill $TEST_PID 2>/dev/null || true
else
    echo -e "${RED}✗${NC} 服务启动失败"
    echo "错误日志:"
    cat /tmp/xhs-test.log
    kill $TEST_PID 2>/dev/null || true
    echo ""
    echo "请运行以下命令查看详细错误:"
    echo "  cd $CURRENT_DIR"
    echo "  source venv/bin/activate"
    echo "  python app.py"
    exit 1
fi
echo ""

# 完成
echo "=================================="
echo "  修复完成！"
echo "=================================="
echo ""
echo "下一步:"
echo "1. 启动服务:"
echo "   sudo systemctl restart xhs-login"
echo ""
echo "2. 查看状态:"
echo "   sudo systemctl status xhs-login"
echo ""
echo "3. 访问登录页:"
echo "   http://localhost:5000"
echo ""
echo "4. 如果还有问题，查看日志:"
echo "   sudo journalctl -u xhs-login -f"
echo ""
