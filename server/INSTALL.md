# 小红书登录服务 - 完整安装顺序

## 📋 安装流程总览

```
1️⃣ 系统环境准备
    ↓
2️⃣ 安装 Node.js 和 npm
    ↓
3️⃣ 安装 Openclaw
    ↓
4️⃣ 安装 Python 环境
    ↓
5️⃣ 部署 Flask 登录服务
    ↓
6️⃣ 配置 Nginx (可选，生产环境推荐)
    ↓
7️⃣ 首次登录
    ↓
8️⃣ 安装 Openclaw Skill
    ↓
9️⃣ 开始使用
```

---

## 详细步骤

### 1️⃣ 系统环境准备

**检查系统版本:**
```bash
# Ubuntu/Debian
cat /etc/os-release

# 推荐: Ubuntu 20.04+ / Debian 10+
# 最低: 2GB 内存, 10GB 磁盘空间
```

**更新系统:**
```bash
sudo apt update
sudo apt upgrade -y
```

**安装基础工具:**
```bash
sudo apt install -y curl wget git build-essential
```

---

### 2️⃣ 安装 Node.js 和 npm

**⚠️ 关键依赖**: Openclaw 需要 Node.js 18+

**方法1: 使用 nvm (推荐)**
```bash
# 安装 nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.0/install.sh | bash

# 重新加载 shell 配置
source ~/.bashrc
# 或如果你用 zsh:
# source ~/.zshrc

# 安装 Node.js LTS
nvm install --lts
nvm use --lts
nvm alias default lts/*

# 验证安装
node --version    # 应该显示 v20.x.x 或更高
npm --version     # 应该显示 10.x.x 或更高
```

**方法2: 使用 NodeSource (备选)**
```bash
# Ubuntu/Debian
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# 验证
node --version
npm --version
```

---

### 3️⃣ 安装 Openclaw

**⚠️ 前置条件**: 必须先完成步骤 2️⃣

```bash
# 全局安装 Openclaw
npm install -g openclaw

# 验证安装
openclaw --version
which openclaw
```

**初始化 Openclaw (交互式):**
```bash
openclaw onboard \
  --auth-choice openai-codex \
  --flow quickstart \
  --skip-channels \
  --skip-skills \
  --skip-ui \
  --skip-daemon
```

**按照提示操作:**
1. 浏览器会自动打开 OpenAI OAuth 页面
2. 登录你的 OpenAI 账号
3. 授权 Openclaw 访问
4. 终端显示 "OpenAI OAuth complete" 表示成功

**启动 Gateway (可选但推荐):**
```bash
openclaw gateway install
openclaw gateway start

# 验证状态
openclaw status
```

**故障排查:**
```bash
# 如果命令找不到
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
nvm use --lts

# 如果 gateway 无法启动
openclaw gateway stop
openclaw gateway start
```

---

### 4️⃣ 安装 Python 环境

**⚠️ 前置条件**: 无依赖，可以与步骤 2️⃣-3️⃣ 并行

```bash
# 安装 Python 3.8+
sudo apt install -y python3 python3-pip python3-venv

# 验证版本
python3 --version   # 应该 >= 3.8
pip3 --version
```

---

### 5️⃣ 部署 Flask 登录服务

**⚠️ 前置条件**: 必须先完成步骤 3️⃣ (Openclaw) 和 4️⃣ (Python)

```bash
# 克隆项目 (如果还没有)
cd ~/
git clone https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill.git
cd xiaohongshu-ops-skill/server

# 一键部署
chmod +x deploy.sh
./deploy.sh
```

**deploy.sh 会自动执行:**
- ✅ 检查依赖 (openclaw, python3)
- ✅ 创建 Python 虚拟环境
- ✅ 安装 Flask 等依赖
- ✅ 配置环境变量
- ✅ 创建日志目录
- ✅ 测试服务
- ✅ 安装 Systemd 服务

**手动部署 (如果自动脚本失败):**
```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
nano .env  # 可选: 修改 Profile 名称

# 创建日志目录
sudo mkdir -p /var/log/xhs-login
sudo chown $USER:$USER /var/log/xhs-login

# 测试运行
python app.py
# 访问 http://localhost:5000 测试
# Ctrl+C 停止
```

**安装为系统服务:**
```bash
# 编辑服务文件,修改用户名和路径
nano xhs-login.service

# 需要修改的地方:
# User=your-username          → User=实际用户名
# Group=your-username         → Group=实际用户名
# WorkingDirectory=/path/to/  → WorkingDirectory=实际路径

# 安装服务
sudo cp xhs-login.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable xhs-login
sudo systemctl start xhs-login

# 验证服务状态
sudo systemctl status xhs-login
```

---

### 6️⃣ 配置 Nginx (生产环境推荐)

**⚠️ 前置条件**: 步骤 5️⃣ 完成并服务正常运行

**⚠️ 本地测试可跳过**: 如果只是本地测试,可以直接访问 `http://localhost:5000`

#### 6.1 安装 Nginx

```bash
# Ubuntu/Debian
sudo apt install -y nginx

# 验证安装
nginx -v
sudo systemctl status nginx
```

#### 6.2 配置反向代理

```bash
# 编辑配置文件,修改域名
cd ~/xiaohongshu-ops-skill/server
nano nginx.conf

# 需要修改的地方:
# server_name xhs-login.yourdomain.com;  → 改为你的实际域名

# 复制配置到 Nginx
sudo cp nginx.conf /etc/nginx/sites-available/xhs-login
sudo ln -s /etc/nginx/sites-available/xhs-login /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 如果测试通过,重启 Nginx
sudo systemctl restart nginx
```

#### 6.3 配置 SSL 证书 (HTTPS)

**方法1: Let's Encrypt (免费,推荐)**
```bash
# 安装 Certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取证书 (替换为你的域名)
sudo certbot --nginx -d xhs-login.yourdomain.com

# 按照提示操作:
# 1. 输入邮箱
# 2. 同意服务条款
# 3. 选择是否共享邮箱 (可选)
# 4. 选择重定向 HTTP 到 HTTPS (推荐选 2)

# 测试自动续期
sudo certbot renew --dry-run
```

**方法2: 自签名证书 (仅用于测试)**
```bash
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/nginx-selfsigned.key \
  -out /etc/ssl/certs/nginx-selfsigned.crt

# 修改 nginx.conf 中的证书路径
```

#### 6.4 配置防火墙

```bash
# 开放 HTTP 和 HTTPS 端口
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw reload

# 验证
sudo ufw status
```

---

### 7️⃣ 首次登录

**⚠️ 前置条件**: 步骤 5️⃣ 或 6️⃣ 完成

```bash
# 检查服务状态
sudo systemctl status xhs-login

# 检查端口是否监听
sudo lsof -i :5000

# 本地访问 (如果没有配置 Nginx)
open http://localhost:5000

# 或通过域名访问 (如果配置了 Nginx + SSL)
open https://xhs-login.yourdomain.com
```

**登录步骤:**
1. 访问登录页面
2. 点击"开始登录"按钮
3. 等待二维码加载 (约 5-10 秒)
4. 用小红书 APP 扫描二维码
5. 在手机上确认登录
6. 页面自动检测登录成功 (每 3 秒检查一次)
7. 看到"登录成功"提示

**验证登录态:**
```bash
# 检查 Profile 是否创建
ls -la ~/.config/openclaw/browser-profiles/xiaohongshu/

# 应该看到:
# - Default/         (浏览器数据)
# - Cookies          (登录凭证)
# - Local Storage/   (本地存储)
```

---

### 8️⃣ 安装 Openclaw Skill

**⚠️ 前置条件**: 步骤 3️⃣ (Openclaw) 和 7️⃣ (首次登录) 完成

**方法1: 通过 Openclaw Chat (推荐)**
```bash
openclaw chat

# 在对话中输入:
帮我安装这个 skill: https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill
```

**方法2: 通过 clawhub**
```bash
clawhub install xiaohongshu-ops
```

**方法3: 手动克隆**
```bash
# 克隆到 Openclaw skills 目录
cd ~/.config/openclaw/skills/
git clone https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill.git

# 重启 Openclaw gateway (如果在运行)
openclaw gateway restart
```

**验证安装:**
```bash
openclaw chat

# 测试 Skill
你: "帮我检查小红书登录状态"

# 如果能看到账号信息,说明集成成功
```

---

### 9️⃣ 开始使用

**⚠️ 前置条件**: 所有步骤完成

```bash
openclaw chat

# 示例命令:

# 1. 发布笔记
你: "帮我发布一篇关于春游的小红书笔记"

# 2. 回复评论
你: "帮我检查并回复最新评论"

# 3. 复刻爆款
你: "帮我复刻这个笔记: https://www.xiaohongshu.com/explore/xxxxx"

# 4. 查看登录状态
你: "帮我检查小红书账号状态"
```

---

## 🔍 依赖关系图

```
Node.js (v18+)
    ↓
Openclaw ──→ Flask Service ──→ Nginx (可选)
    ↓            ↓                 ↓
Browser     Python 3.8+        SSL证书 (可选)
Profile         ↓
    ↑      登录态保存
    └──────────┘
         ↓
   Openclaw Skill
```

---

## ⚠️ 常见错误和解决方案

### 错误1: `openclaw: command not found`

**原因**: Node.js 未安装或 PATH 未配置

**解决:**
```bash
# 重新加载 nvm
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
nvm use --lts

# 验证
which openclaw
```

### 错误2: `pip: command not found`

**原因**: Python 未安装

**解决:**
```bash
sudo apt install -y python3 python3-pip python3-venv
python3 --version
```

### 错误3: Flask 服务启动失败

**原因**: 端口 5000 被占用或 Openclaw 未安装

**解决:**
```bash
# 检查端口占用
sudo lsof -i :5000
# 如果有进程占用,kill 掉或修改 app.py 的端口

# 检查 Openclaw
openclaw --version
which openclaw
```

### 错误4: 二维码不显示

**原因**: Openclaw 浏览器启动失败

**解决:**
```bash
# 查看详细日志
sudo journalctl -u xhs-login -n 50

# 手动测试 Openclaw 浏览器
openclaw browser start --profile xiaohongshu
# 应该能看到浏览器启动
```

### 错误5: Nginx 配置测试失败

**原因**: 配置文件语法错误或证书路径错误

**解决:**
```bash
# 查看详细错误
sudo nginx -t

# 检查证书路径
ls -la /etc/letsencrypt/live/xhs-login.yourdomain.com/

# 如果没有证书,先注释掉 SSL 相关配置
```

---

## 📝 快速检查清单

安装完成后,按顺序检查:

- [ ] Node.js 已安装: `node --version` 显示 v18+
- [ ] Openclaw 已安装: `openclaw --version` 有输出
- [ ] Openclaw 已配置: `openclaw status` 显示正常
- [ ] Python 已安装: `python3 --version` 显示 3.8+
- [ ] Flask 服务运行: `sudo systemctl status xhs-login` 显示 active
- [ ] 端口监听正常: `sudo lsof -i :5000` 有输出
- [ ] 登录页面可访问: 浏览器打开 http://localhost:5000
- [ ] 二维码可显示: 点击"开始登录"后能看到二维码
- [ ] 登录成功: 扫码后显示"登录成功"
- [ ] Profile 已创建: `ls ~/.config/openclaw/browser-profiles/xiaohongshu/` 有内容
- [ ] Skill 已安装: `openclaw chat` 可以使用小红书相关命令

---

## 🎯 推荐安装顺序 (最优路径)

### 本地测试环境 (最快)

```bash
# 1. 安装 Node.js + Openclaw (10分钟)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.0/install.sh | bash
source ~/.bashrc
nvm install --lts
npm install -g openclaw
openclaw onboard --auth-choice openai-codex

# 2. 部署 Flask 服务 (5分钟)
cd ~/xiaohongshu-ops-skill/server
./deploy.sh
python app.py

# 3. 首次登录 (2分钟)
open http://localhost:5000
# 扫码登录

# 4. 安装 Skill (2分钟)
openclaw chat
帮我安装这个 skill: https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill

# 总耗时: 约 20 分钟
```

### 生产环境 (完整)

```bash
# 1. 系统准备 (5分钟)
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git build-essential nginx certbot python3-certbot-nginx

# 2. Node.js + Openclaw (10分钟)
# (同上)

# 3. Flask 服务 + Systemd (10分钟)
cd ~/xiaohongshu-ops-skill/server
./deploy.sh
sudo systemctl start xhs-login
sudo systemctl enable xhs-login

# 4. Nginx + SSL (5分钟)
sudo cp nginx.conf /etc/nginx/sites-available/xhs-login
sudo ln -s /etc/nginx/sites-available/xhs-login /etc/nginx/sites-enabled/
sudo certbot --nginx -d xhs-login.yourdomain.com
sudo systemctl restart nginx

# 5. 首次登录 (2分钟)
open https://xhs-login.yourdomain.com

# 6. 安装 Skill (2分钟)
# (同上)

# 总耗时: 约 35 分钟
```

---

## 📞 需要帮助?

如果遇到问题:

1. 先查看本文档的"常见错误"部分
2. 查看详细日志: `sudo journalctl -u xhs-login -f`
3. 查看完整文档: [DEPLOYMENT.md](DEPLOYMENT.md)
4. 提交 Issue: https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill/issues

---

**现在你知道完整的安装顺序了！按步骤操作即可。** 🦞
