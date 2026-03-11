# 小红书登录服务 - 部署指南

## 📋 目录
- [系统架构](#系统架构)
- [环境准备](#环境准备)
- [安装步骤](#安装步骤)
- [Nginx配置](#nginx配置)
- [Openclaw集成](#openclaw集成)
- [使用说明](#使用说明)
- [故障排查](#故障排查)
- [安全建议](#安全建议)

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

**核心原理:**
1. 用户通过Web界面扫码登录小红书
2. 登录态保存在 `~/.config/openclaw/browser-profiles/xiaohongshu/`
3. Openclaw Skill 发布内容时自动复用该 Profile
4. 无需重复登录,一次扫码永久有效

---

## 🔧 环境准备

### 服务器要求
- **操作系统**: Ubuntu 20.04+ / CentOS 7+ / Debian 10+
- **内存**: 最低 2GB (推荐 4GB+)
- **存储**: 至少 10GB 可用空间
- **网络**: 公网IP + 域名 (用于远程访问)

### 必需软件
```bash
# 检查是否已安装
python3 --version  # Python 3.8+
nginx -v           # Nginx 1.18+
openclaw --version # Openclaw 最新版

# Node.js 和 npm (Openclaw 依赖)
node --version     # Node 18+
npm --version
```

---

## 📦 安装步骤

### 1. 安装 Openclaw

如果还未安装 Openclaw,请先安装:

```bash
# 使用 nvm 安装 Node.js (推荐)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.0/install.sh | bash
source ~/.bashrc
nvm install --lts

# 安装 Openclaw
npm install -g openclaw

# 初始化配置
openclaw onboard --auth-choice openai-codex
```

详细安装步骤参考: [Openclaw一键安装.md](../Openclaw一键安装.md)

### 2. 克隆项目

```bash
# 克隆仓库
cd ~/
git clone https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill.git
cd xiaohongshu-ops-skill/server
```

### 3. 安装 Python 依赖

```bash
# 创建虚拟环境 (推荐)
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 4. 配置环境变量

```bash
# 复制配置文件
cp .env.example .env

# 编辑配置 (可选)
nano .env
```

`.env` 文件内容:
```bash
XHS_PROFILE_NAME=xiaohongshu  # Profile名称,默认即可
FLASK_ENV=production
FLASK_DEBUG=0
```

### 5. 创建日志目录

```bash
sudo mkdir -p /var/log/xhs-login
sudo chown $USER:$USER /var/log/xhs-login
```

### 6. 测试运行

```bash
# 开发环境测试
python app.py

# 访问 http://localhost:5000 测试是否正常
```

如果能看到登录页面,说明安装成功!

---

## 🌐 Nginx 配置

### 1. 安装 Nginx

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install nginx

# CentOS
sudo yum install nginx
```

### 2. 配置 SSL 证书 (推荐使用 Let's Encrypt)

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书 (替换为你的域名)
sudo certbot --nginx -d xhs-login.yourdomain.com
```

### 3. 配置 Nginx

```bash
# 复制配置文件
sudo cp nginx.conf /etc/nginx/sites-available/xhs-login

# 编辑配置,修改域名
sudo nano /etc/nginx/sites-available/xhs-login

# 需要修改的地方:
# - server_name: 改为你的域名
# - ssl_certificate: 证书路径
# - ssl_certificate_key: 私钥路径

# 创建软链接
sudo ln -s /etc/nginx/sites-available/xhs-login /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

### 4. 配置防火墙

```bash
# 开放 HTTP 和 HTTPS 端口
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw reload
```

---

## 🚀 生产环境部署

### 使用 Systemd 管理服务

```bash
# 编辑服务文件,修改用户名和路径
nano xhs-login.service

# 需要修改:
# - User=your-username
# - Group=your-username
# - WorkingDirectory=/path/to/xiaohongshu-ops-skill/server
# - Environment PATH (确保包含 openclaw 路径)

# 复制到 systemd 目录
sudo cp xhs-login.service /etc/systemd/system/

# 重载服务
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start xhs-login

# 设置开机自启
sudo systemctl enable xhs-login

# 查看状态
sudo systemctl status xhs-login

# 查看日志
sudo journalctl -u xhs-login -f
```

---

## 🔗 Openclaw 集成

### 1. 修改 Skill 配置

在 `SKILL.md` 或 `references/xhs-runtime-rules.md` 中,确保使用正确的 Profile:

```markdown
- 默认仅用内置浏览器：`profile="xiaohongshu"`
```

### 2. 使用示例

登录完成后,直接使用 Openclaw Skill:

```bash
# 启动 Openclaw
openclaw chat

# 发布笔记 (自动使用已登录的 Profile)
帮我发布一篇关于XX的小红书笔记

# 回复评论
帮我检查并回复最新评论

# 复刻爆款
帮我复刻这个爆款笔记: https://www.xiaohongshu.com/explore/xxxxx
```

**无需重复登录!** Openclaw 会自动使用 `xiaohongshu` Profile 中保存的登录态。

---

## 📖 使用说明

### 首次登录流程

1. **访问登录页面**
   ```
   https://xhs-login.yourdomain.com
   ```

2. **点击"开始登录"按钮**
   - 系统会启动 Openclaw 浏览器
   - 打开小红书登录页
   - 生成二维码

3. **扫码登录**
   - 使用小红书APP扫描页面上的二维码
   - 在手机上确认登录

4. **自动检测**
   - 页面会自动检测登录状态 (每3秒)
   - 登录成功后显示账号信息

5. **完成**
   - 登录态已保存到服务器
   - 可以关闭页面,开始使用 Openclaw

### 后续使用

登录一次后,Openclaw 会自动使用已保存的登录态:

```bash
# 直接发布内容,无需重新登录
openclaw chat

你: "帮我发布一篇笔记"
# AI 会自动使用 xiaohongshu Profile 发布
```

### 多账号支持

如果需要管理多个小红书账号:

1. **修改环境变量**
   ```bash
   # .env 文件
   XHS_PROFILE_NAME=xiaohongshu-account2
   ```

2. **重启服务**
   ```bash
   sudo systemctl restart xhs-login
   ```

3. **重新登录**
   - 访问登录页,扫码登录第二个账号

4. **使用时指定 Profile**
   ```bash
   # 在 SKILL.md 中修改 profile 名称
   profile="xiaohongshu-account2"
   ```

---

## 🔍 故障排查

### 1. 访问登录页面 404

**检查 Nginx 配置:**
```bash
sudo nginx -t
sudo systemctl status nginx
```

**检查 Flask 服务:**
```bash
sudo systemctl status xhs-login
curl http://localhost:5000/health
```

### 2. 二维码不显示

**检查 Openclaw 是否安装:**
```bash
which openclaw
openclaw --version
```

**检查服务日志:**
```bash
tail -f /var/log/xhs-login/error.log
```

**手动测试:**
```bash
cd ~/xiaohongshu-ops-skill/server
source venv/bin/activate
python app.py
```

### 3. 扫码后没反应

**检查 Profile 路径:**
```bash
ls -la ~/.config/openclaw/browser-profiles/xiaohongshu/
```

**手动测试登录检测:**
```bash
openclaw chat

你: "帮我检查小红书登录状态"
```

### 4. Openclaw Skill 提示未登录

**验证 Profile 名称一致:**
- `.env` 中的 `XHS_PROFILE_NAME`
- `SKILL.md` 中的 `profile=` 参数

**重新加载 Profile:**
```bash
openclaw browser start --profile xiaohongshu
# 手动访问 https://creator.xiaohongshu.com 确认已登录
```

### 5. 服务启动失败

**检查端口占用:**
```bash
sudo lsof -i :5000
```

**检查权限:**
```bash
ls -la ~/.config/openclaw/browser-profiles/
# 确保当前用户有读写权限
```

---

## 🔒 安全建议

### 1. 限制访问

**仅允许特定 IP 访问 (Nginx):**
```nginx
location / {
    allow 123.45.67.89;  # 你的IP
    deny all;

    proxy_pass http://127.0.0.1:5000;
}
```

**或使用 HTTP Basic Auth:**
```bash
# 创建密码文件
sudo htpasswd -c /etc/nginx/.htpasswd admin

# Nginx 配置
location / {
    auth_basic "Restricted Access";
    auth_basic_user_file /etc/nginx/.htpasswd;

    proxy_pass http://127.0.0.1:5000;
}
```

### 2. 使用 HTTPS

**强制 HTTPS:**
```nginx
# HTTP 自动跳转到 HTTPS
server {
    listen 80;
    server_name xhs-login.yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

### 3. 定期更新证书

```bash
# Let's Encrypt 证书自动续期
sudo certbot renew --dry-run
```

### 4. 备份 Profile

```bash
# 定期备份登录态
tar -czf ~/xhs-profile-backup-$(date +%Y%m%d).tar.gz \
    ~/.config/openclaw/browser-profiles/xiaohongshu/

# 恢复备份
tar -xzf ~/xhs-profile-backup-20260311.tar.gz -C ~/
```

### 5. 监控日志

```bash
# 设置日志轮转
sudo nano /etc/logrotate.d/xhs-login

# 内容:
/var/log/xhs-login/*.log {
    daily
    rotate 7
    compress
    missingok
    notifempty
}
```

---

## 📊 系统监控

### 健康检查

```bash
# 检查服务健康状态
curl https://xhs-login.yourdomain.com/health

# 返回示例:
{
  "status": "healthy",
  "timestamp": 1710144000.0,
  "profile_path": "/home/user/.config/openclaw/browser-profiles/xiaohongshu",
  "openclaw_installed": true
}
```

### 监控脚本

创建监控脚本 `monitor.sh`:

```bash
#!/bin/bash
# 监控 XHS 登录服务

HEALTH_URL="http://localhost:5000/health"
LOG_FILE="/var/log/xhs-login/monitor.log"

check_health() {
    response=$(curl -s -o /dev/null -w "%{http_code}" $HEALTH_URL)

    if [ "$response" = "200" ]; then
        echo "[$(date)] ✓ Service is healthy" >> $LOG_FILE
    else
        echo "[$(date)] ✗ Service is down (HTTP $response)" >> $LOG_FILE
        # 可以在这里添加告警逻辑,如发送邮件或钉钉通知
        sudo systemctl restart xhs-login
    fi
}

check_health
```

添加到 Crontab:
```bash
# 每5分钟检查一次
*/5 * * * * /path/to/monitor.sh
```

---

## 🎯 快速参考

### 常用命令

```bash
# 启动服务
sudo systemctl start xhs-login

# 停止服务
sudo systemctl stop xhs-login

# 重启服务
sudo systemctl restart xhs-login

# 查看状态
sudo systemctl status xhs-login

# 查看日志
sudo journalctl -u xhs-login -f
tail -f /var/log/xhs-login/access.log

# 重启 Nginx
sudo systemctl restart nginx

# 测试 Nginx 配置
sudo nginx -t

# 查看 Profile
ls -la ~/.config/openclaw/browser-profiles/xiaohongshu/

# 清理 Profile (重新登录)
rm -rf ~/.config/openclaw/browser-profiles/xiaohongshu/
```

### 文件结构

```
xiaohongshu-ops-skill/
├── server/
│   ├── app.py                    # Flask 主程序
│   ├── requirements.txt          # Python 依赖
│   ├── gunicorn.conf.py         # Gunicorn 配置
│   ├── nginx.conf               # Nginx 配置模板
│   ├── xhs-login.service        # Systemd 服务
│   ├── .env.example             # 环境变量示例
│   └── templates/
│       └── index.html           # 登录页面
├── SKILL.md                     # Openclaw Skill 主文件
└── references/
    └── xhs-runtime-rules.md     # 浏览器操作规则
```

---

## 💡 常见问题

**Q: 登录后多久会过期?**
A: 小红书登录态通常可保持数周甚至数月,除非:
- 小红书强制退出登录
- 清理了 Profile 目录
- IP 变化触发安全检查

**Q: 可以同时登录多个账号吗?**
A: 可以,为每个账号创建独立的 Profile 即可。

**Q: 服务器重启后需要重新登录吗?**
A: 不需要,Profile 已持久化保存。

**Q: 安全吗?会不会泄漏账号?**
A:
- 登录态保存在服务器本地,不会上传
- 建议配置 HTTPS + IP 白名单
- Profile 文件权限仅限当前用户

**Q: 可以在 Docker 中运行吗?**
A: 可以,但需要额外配置 X11 或使用 Headless 浏览器,后续可提供 Dockerfile。

---

## 📞 技术支持

- **GitHub Issues**: https://github.com/Xiangyu-CAS/xiaohongshu-ops-skill/issues
- **Openclaw 文档**: https://openclaw.com/docs
- **本项目文档**: 查看 `README.md` 和 `SKILL.md`

---

## 🎉 完成!

现在你可以:

1. ✅ 通过域名访问登录页面
2. ✅ 扫码登录小红书
3. ✅ 使用 Openclaw 自动发布内容
4. ✅ 无需重复登录

祝使用愉快! 🦞
