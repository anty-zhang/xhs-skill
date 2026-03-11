#!/bin/bash
# 小红书登录服务 - 故障诊断脚本

echo "=================================="
echo "  小红书登录服务 - 故障诊断"
echo "=================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_check() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓${NC} $2"
    else
        echo -e "${RED}✗${NC} $2"
    fi
}

# 1. 检查系统信息
echo "[1/10] 系统信息"
echo "操作系统: $(uname -s)"
echo "内核版本: $(uname -r)"
echo "Python版本: $(python3 --version 2>&1)"
echo "Node版本: $(node --version 2>&1)"
echo ""

# 2. 检查 Openclaw
echo "[2/10] 检查 Openclaw"
if command -v openclaw &> /dev/null; then
    print_check 0 "Openclaw 已安装"
    echo "   版本: $(openclaw --version 2>&1 | head -1)"
else
    print_check 1 "Openclaw 未安装"
    echo -e "${YELLOW}   解决方案: npm install -g openclaw${NC}"
fi
echo ""

# 3. 检查 Python 虚拟环境
echo "[3/10] 检查 Python 虚拟环境"
if [ -d "venv" ]; then
    print_check 0 "虚拟环境存在"
    if [ -f "venv/bin/activate" ]; then
        print_check 0 "激活脚本存在"
    else
        print_check 1 "激活脚本不存在"
    fi
else
    print_check 1 "虚拟环境不存在"
    echo -e "${YELLOW}   解决方案: python3 -m venv venv${NC}"
fi
echo ""

# 4. 检查依赖
echo "[4/10] 检查 Python 依赖"
if [ -f "requirements.txt" ]; then
    print_check 0 "requirements.txt 存在"

    if [ -d "venv" ]; then
        source venv/bin/activate 2>/dev/null

        missing_deps=0
        while IFS= read -r line; do
            pkg=$(echo "$line" | cut -d'=' -f1)
            if ! python3 -c "import $pkg" 2>/dev/null; then
                echo -e "${RED}   ✗ 缺少: $pkg${NC}"
                missing_deps=$((missing_deps + 1))
            fi
        done < <(grep -v '^#' requirements.txt | grep -v '^$' | sed 's/-/_/g')

        if [ $missing_deps -eq 0 ]; then
            print_check 0 "所有依赖已安装"
        else
            print_check 1 "$missing_deps 个依赖缺失"
            echo -e "${YELLOW}   解决方案: pip install -r requirements.txt${NC}"
        fi
    fi
else
    print_check 1 "requirements.txt 不存在"
fi
echo ""

# 5. 检查端口占用
echo "[5/10] 检查端口 5000"
if lsof -i :5000 &> /dev/null; then
    print_check 1 "端口 5000 被占用"
    echo "   占用进程:"
    lsof -i :5000 | head -5
    echo -e "${YELLOW}   解决方案: 停止占用进程或修改 app.py 端口${NC}"
else
    print_check 0 "端口 5000 可用"
fi
echo ""

# 6. 检查文件权限
echo "[6/10] 检查文件权限"
if [ -f "app.py" ]; then
    print_check 0 "app.py 存在"
    if [ -r "app.py" ]; then
        print_check 0 "app.py 可读"
    else
        print_check 1 "app.py 不可读"
    fi
else
    print_check 1 "app.py 不存在"
fi
echo ""

# 7. 检查日志目录
echo "[7/10] 检查日志目录"
if [ -d "/var/log/xhs-login" ]; then
    print_check 0 "/var/log/xhs-login 存在"
    if [ -w "/var/log/xhs-login" ]; then
        print_check 0 "日志目录可写"
    else
        print_check 1 "日志目录不可写"
        echo -e "${YELLOW}   解决方案: sudo chown $USER:$USER /var/log/xhs-login${NC}"
    fi
else
    print_check 1 "/var/log/xhs-login 不存在"
    echo -e "${YELLOW}   解决方案: sudo mkdir -p /var/log/xhs-login && sudo chown $USER:$USER /var/log/xhs-login${NC}"
fi
echo ""

# 8. 检查 Systemd 服务
echo "[8/10] 检查 Systemd 服务"
if systemctl list-unit-files | grep -q xhs-login.service; then
    print_check 0 "服务已安装"

    if systemctl is-active --quiet xhs-login; then
        print_check 0 "服务正在运行"
    else
        print_check 1 "服务未运行"
        echo "   状态: $(systemctl is-active xhs-login 2>&1)"
    fi

    if systemctl is-enabled --quiet xhs-login; then
        print_check 0 "服务已启用自动启动"
    else
        print_check 1 "服务未启用自动启动"
    fi
else
    print_check 1 "服务未安装"
    echo -e "${YELLOW}   解决方案: sudo cp xhs-login.service /etc/systemd/system/${NC}"
fi
echo ""

# 9. 检查 Openclaw Profile
echo "[9/10] 检查 Openclaw Profile"
PROFILE_PATH="$HOME/.config/openclaw/browser-profiles/xiaohongshu"
if [ -d "$PROFILE_PATH" ]; then
    print_check 0 "Profile 目录存在"

    if [ -d "$PROFILE_PATH/Default" ]; then
        print_check 0 "浏览器数据存在"
    else
        print_check 1 "浏览器数据不存在"
    fi
else
    print_check 1 "Profile 不存在 (首次运行正常)"
    echo "   路径: $PROFILE_PATH"
fi
echo ""

# 10. 检查网络连接
echo "[10/10] 检查网络连接"
if curl -s --connect-timeout 5 http://localhost:5000/health &> /dev/null; then
    print_check 0 "服务健康检查通过"
else
    print_check 1 "服务健康检查失败"
    echo -e "${YELLOW}   服务可能未启动${NC}"
fi
echo ""

# 总结
echo "=================================="
echo "  诊断完成"
echo "=================================="
echo ""
echo "如果发现问题，请查看详细日志:"
echo "  sudo journalctl -u xhs-login -n 50"
echo ""
echo "手动测试启动:"
echo "  cd $(pwd)"
echo "  source venv/bin/activate"
echo "  python app.py"
echo ""
