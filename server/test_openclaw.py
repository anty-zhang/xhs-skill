#!/usr/bin/env python3
"""
简化测试版本 - 直接测试 openclaw 调用
"""

import subprocess
import shutil
from pathlib import Path

print("=== 简化测试：openclaw 调用 ===\n")

# 1. 检查 openclaw 是否存在
print("1. 检查 openclaw...")
openclaw_path = shutil.which('openclaw')
if openclaw_path:
    print(f"✓ openclaw 找到: {openclaw_path}")
else:
    print("✗ openclaw 未找到")
    print("请执行:")
    print("  export NVM_DIR=\"$HOME/.nvm\"")
    print("  [ -s \"$NVM_DIR/nvm.sh\" ] && . \"$NVM_DIR/nvm.sh\"")
    print("  nvm use --lts")
    exit(1)

print()

# 2. 测试简单命令
print("2. 测试 openclaw 命令...")
try:
    result = subprocess.run(
        ['openclaw', '--version'],
        capture_output=True,
        timeout=5
    )
    print(f"✓ 版本: {result.stdout.decode().strip()}")
except Exception as e:
    print(f"✗ 执行失败: {e}")
    exit(1)

print()

# 3. 测试 chat 命令
print("3. 测试 openclaw chat...")
try:
    result = subprocess.run(
        ['openclaw', 'chat', '--non-interactive'],
        input=b'test',
        capture_output=True,
        timeout=10
    )
    print(f"返回码: {result.returncode}")
    print(f"stdout 长度: {len(result.stdout)}")
    print(f"stderr 长度: {len(result.stderr)}")

    if result.stderr:
        print(f"stderr: {result.stderr.decode()[:200]}")

    if result.returncode == 0:
        print("✓ 命令执行成功")
    else:
        print(f"✗ 命令返回错误码: {result.returncode}")

except Exception as e:
    print(f"✗ 执行失败: {e}")
    exit(1)

print()

# 4. 测试截图路径
print("4. 测试截图路径...")
screenshot_path = Path('/tmp/xhs-qrcode-test.png')
try:
    screenshot_path.touch()
    print(f"✓ 可以写入: {screenshot_path}")
    screenshot_path.unlink()
except Exception as e:
    print(f"✗ 无法写入: {e}")
    print(f"请执行: sudo chmod 777 /tmp")

print()

# 5. 测试 Profile 路径
print("5. 测试 Profile 路径...")
profile_path = Path.home() / '.config' / 'openclaw' / 'browser-profiles' / 'xiaohongshu'
if profile_path.exists():
    print(f"✓ Profile 存在: {profile_path}")
else:
    print(f"! Profile 不存在: {profile_path}")
    print(f"  (首次使用正常)")

print()
print("=== 测试完成 ===")
print()
print("如果所有测试通过，请运行:")
print("  python app.py")
