# 小红书登录服务

## 🎯 快速开始

### 方案概述

通过 Flask Web 服务提供扫码登录界面，登录态保存到服务器，Openclaw 复用登录信息自动发布内容。

**核心优势:**
- ✅ 远程扫码登录，无需 VNC/远程桌面
- ✅ 登录态持久化，一次扫码永久有效
- ✅ Openclaw 自动复用，无需重复登录
- ✅ Web 界面友好，支持多账号管理

---

## 📦 安装

### 1. 快速部署（推荐）

```bash
cd server
./deploy.sh
```

脚本会自动完成:
- ✅ 检查依赖
- ✅ 安装 Python 环境
- ✅ 配置 Systemd 服务
- ✅ 创建日志目录

### 2. 手动安装

```bash
# 安装依赖
cd server
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env

# 测试运行
python app.py
```

访问 `http://localhost:5000` 测试是否正常。

---

## 🚀 生产部署

### 启动服务

```bash
# 使用 Systemd 管理
sudo systemctl start xhs-login
sudo systemctl enable xhs-login

# 查看状态
sudo systemctl status xhs-login

# 查看日志
sudo journalctl -u xhs-login -f
```

### 配置 Nginx

```bash
# 编辑配置文件，修改域名
nano server/nginx.conf

# 复制到 Nginx 目录
sudo cp server/nginx.conf /etc/nginx/sites-available/xhs-login
sudo ln -s /etc/nginx/sites-available/xhs-login /etc/nginx/sites-enabled/

# 测试并重启
sudo nginx -t
sudo systemctl restart nginx
```

### 配置 SSL (推荐)

```bash
# 使用 Let's Encrypt
sudo certbot --nginx -d xhs-login.yourdomain.com
```

---

## 📖 使用说明

### 1. 首次登录

1. 访问登录页面: `https://xhs-login.yourdomain.com`
2. 点击"开始登录"按钮
3. 扫描页面上的二维码
4. 等待自动检测登录成功

### 2. 使用 Openclaw 发布内容

登录完成后,直接使用 Openclaw Skill:

```bash
openclaw chat

# 发布笔记（自动使用已登录状态）
你: "帮我发布一篇关于春游的小红书笔记"

# 回复评论
你: "帮我检查并回复最新评论"

# 复刻爆款
你: "帮我复刻这个笔记: https://www.xiaohongshu.com/explore/xxxxx"
```

**无需重复登录!** Openclaw 会自动使用保存的登录态。

---

## 🏗️ 系统架构

```
用户浏览器 (https://xhs-login.yourdomain.com)
    ↓
Nginx (反向代理 + SSL)
    ↓
Flask Web Server (5000端口)
    ↓
Openclaw Browser (profile=xiaohongshu)
    ↓
小红书登录态 (持久化保存)
    ↑
Openclaw Skill (复用登录态发布内容)
```

---

## 📁 文件结构

```
server/
├── app.py                    # Flask 主程序
├── requirements.txt          # Python 依赖
├── gunicorn.conf.py         # Gunicorn 配置
├── nginx.conf               # Nginx 配置模板
├── xhs-login.service        # Systemd 服务
├── deploy.sh                # 一键部署脚本
├── .env.example             # 环境变量示例
├── templates/
│   └── index.html           # 登录页面
├── DEPLOYMENT.md            # 详细部署文档
└── INTEGRATION.md           # Openclaw 集成说明
```

---

## 🔒 安全建议

### 1. 限制访问

**方法1: IP 白名单 (Nginx)**
```nginx
location / {
    allow 123.45.67.89;  # 你的IP
    deny all;
    proxy_pass http://127.0.0.1:5000;
}
```

**方法2: HTTP Basic Auth**
```bash
sudo htpasswd -c /etc/nginx/.htpasswd admin
```

### 2. 使用 HTTPS

生产环境必须启用 HTTPS，防止登录信息泄漏。

### 3. 定期备份 Profile

```bash
# 备份登录态
tar -czf ~/xhs-profile-backup.tar.gz \
    ~/.config/openclaw/browser-profiles/xiaohongshu/
```

---

## 🔍 故障排查

### 服务无法启动

```bash
# 检查端口占用
sudo lsof -i :5000

# 查看详细日志
sudo journalctl -u xhs-login -n 50

# 手动测试
cd server
source venv/bin/activate
python app.py
```

### 二维码不显示

```bash
# 检查 Openclaw 是否安装
which openclaw
openclaw --version

# 查看错误日志
tail -f /var/log/xhs-login/error.log
```

### Openclaw 提示未登录

```bash
# 验证 Profile 存在
ls -la ~/.config/openclaw/browser-profiles/xiaohongshu/

# 手动测试登录
openclaw browser start --profile xiaohongshu
# 访问 https://creator.xiaohongshu.com 确认已登录
```

---

## 📚 文档

- **[DEPLOYMENT.md](server/DEPLOYMENT.md)** - 完整部署指南
- **[INTEGRATION.md](server/INTEGRATION.md)** - Openclaw 集成说明
- **[SKILL.md](SKILL.md)** - Openclaw Skill 使用文档

---

## 🎉 完成

现在你可以:
- ✅ 通过域名远程登录小红书
- ✅ 使用 Openclaw 自动发布内容
- ✅ 无需重复扫码登录

详细使用方法请查看 [DEPLOYMENT.md](server/DEPLOYMENT.md)

有问题? 提交 [GitHub Issue](https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill/issues) 🦞
