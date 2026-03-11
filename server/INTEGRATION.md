# 小红书登录服务集成说明

## 概述

本服务提供 Web 界面扫码登录小红书,登录态自动保存到 Openclaw 浏览器 Profile,供 Skill 复用。

---

## 集成方式

### 1. Profile 自动检测

Openclaw Skill 会自动使用 `xiaohongshu` Profile (可在 `.env` 中配置)。

在 `SKILL.md` 和 `references/xhs-runtime-rules.md` 中确保配置:

```markdown
- 默认仅用内置浏览器：`profile="xiaohongshu"`
```

### 2. 使用示例

**发布笔记:**
```bash
openclaw chat

你: "帮我发布一篇关于春游的小红书笔记"

# AI 会自动:
# 1. 启动 profile=xiaohongshu 浏览器
# 2. 检测到已登录状态
# 3. 执行发布流程
```

**回复评论:**
```bash
你: "帮我检查并回复最新评论"

# AI 自动使用已登录 Profile 访问通知页
```

---

## 技术细节

### Profile 位置
```bash
~/.config/openclaw/browser-profiles/xiaohongshu/
```

### 登录态持久化

登录后,以下数据保存在 Profile:
- Cookies (web_session, xsec_token 等)
- LocalStorage
- SessionStorage
- IndexedDB

### 验证登录状态

在 Skill 中可以添加登录检测:

```markdown
## 发布前检查 (可选)

1. 先检查登录态:
   - 打开 creator.xiaohongshu.com
   - evaluate: 检查是否有"发布笔记"按钮
   - 若无,提示用户访问登录服务
```

---

## 多账号支持

### 方法1: 环境变量切换

```bash
# 账号A
XHS_PROFILE_NAME=xiaohongshu-account-a python app.py

# 账号B
XHS_PROFILE_NAME=xiaohongshu-account-b python app.py
```

### 方法2: 在 Skill 中动态指定

修改 `SKILL.md`:

```markdown
## 0.2 浏览器稳定规则

- 默认 profile: `xiaohongshu`
- 如需切换账号,使用环境变量: `XHS_ACCOUNT=account-a`
- 优先级: 环境变量 > 默认配置
```

在使用时:
```bash
XHS_ACCOUNT=account-a openclaw chat
# 使用 account-a 的登录态
```

---

## API 端点 (可选扩展)

如果需要编程方式集成,可以使用以下 API:

### 获取登录状态
```bash
curl http://localhost:5000/api/status

# 返回:
{
  "status": "logged_in",
  "message": "登录成功! 账号: 用户昵称",
  "account_info": {
    "name": "用户昵称",
    "login_time": 1710144000.0
  }
}
```

### 获取 Profile 信息
```bash
curl http://localhost:5000/api/profile-info

# 返回:
{
  "profile_name": "xiaohongshu",
  "profile_path": "/home/user/.config/openclaw/browser-profiles/xiaohongshu",
  "profile_exists": true,
  "profile_size_mb": 15.6,
  "login_state": {...}
}
```

---

## 故障处理

### 如果 Skill 检测到未登录

**方法1: 自动提示 (推荐)**

在 Skill 中添加:

```markdown
## 登录态检查失败处理

若检测到未登录:
1. 停止当前操作
2. 提示用户: "请先访问 https://xhs-login.yourdomain.com 完成登录"
3. 不执行后续发布动作
```

**方法2: 自动跳转 (可选)**

在 Flask 服务中添加跳转逻辑:

```python
@app.route('/api/login-required')
def login_required():
    """当 Skill 检测到未登录时调用此接口"""
    return jsonify({
        'message': '请访问登录页面完成扫码',
        'url': 'https://xhs-login.yourdomain.com'
    })
```

---

## 安全加固

### 1. Profile 权限控制

```bash
# 限制 Profile 目录权限
chmod 700 ~/.config/openclaw/browser-profiles/xiaohongshu/
```

### 2. API 访问限制

在 `app.py` 中添加 Token 验证:

```python
API_TOKEN = os.getenv('API_TOKEN', 'your-secret-token')

@app.before_request
def verify_token():
    if request.path.startswith('/api/'):
        token = request.headers.get('X-API-Token')
        if token != API_TOKEN:
            return jsonify({'error': 'Unauthorized'}), 401
```

使用时:
```bash
curl -H "X-API-Token: your-secret-token" http://localhost:5000/api/status
```

---

## 最佳实践

### 1. 定期检查登录态

建议每天检查一次登录状态:

```bash
# Crontab
0 9 * * * curl http://localhost:5000/api/profile-info
```

### 2. 登录失效通知

在 `app.py` 中添加通知逻辑:

```python
def send_notification(message):
    """发送通知 (飞书/钉钉/邮件)"""
    # 实现你的通知逻辑
    pass

@app.route('/api/check-login', methods=['POST'])
def check_login():
    # ... 原有逻辑 ...

    if not result.get('logged_in'):
        # 超过24小时未登录,发送通知
        if time.time() - login_state.get('last_check', 0) > 86400:
            send_notification('小红书登录已失效,请重新登录')
```

### 3. 备份 Profile

每次登录成功后自动备份:

```python
import shutil

@app.route('/api/check-login', methods=['POST'])
def check_login():
    # ... 登录成功后 ...

    if result.get('logged_in'):
        # 备份 Profile
        backup_path = f"/tmp/xhs-profile-backup-{int(time.time())}.tar.gz"
        shutil.make_archive(backup_path[:-7], 'gztar', PROFILE_PATH)
```

---

## 完成!

现在 Openclaw Skill 可以无缝使用 Web 登录服务保存的登录态了! 🎉
