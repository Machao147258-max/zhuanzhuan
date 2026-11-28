# -*- coding: utf-8 -*-
"""全盘搜索 local_use_only_value / zztk 在 App 数据目录。"""
import subprocess, sys, os
sys.stdout.reconfigure(encoding='utf-8')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
SER = "127.0.0.1:7555"

def adb(*args):
    r = subprocess.run([ADB, "-s", SER] + list(args), capture_output=True, timeout=90)
    return r.stdout.decode('utf-8', 'replace')

# 1. 全盘 find xml 中包含 local_use_only
cmd = "grep -rl local_use_only /data/data/com.wuba.zhuanzhuan/ 2>/dev/null"
out = adb("shell", "su", "-c", cmd)
print("=== grep -rl local_use_only ===")
print(out or "(none)")

# 2. databases
out = adb("shell", "su", "-c", "ls -la /data/data/com.wuba.zhuanzhuan/databases/ 2>/dev/null")
print("=== databases ===")
print(out or "(none)")

# 3. files / no_backup / app_webview
for d in ["files", "no_backup", "app_webview", "cache"]:
    out = adb("shell", "su", "-c", "ls -la /data/data/com.wuba.zhuanzhuan/%s/ 2>/dev/null | head -30" % d)
    print("=== %s ===" % d)
    print(out or "(none)")