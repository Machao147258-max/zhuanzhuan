# -*- coding: utf-8 -*-
"""部署 arm64 frida-server 到 7555 并启动验证"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

def run(args, timeout=60):
    r = subprocess.run(args, capture_output=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).decode('utf-8', errors='replace')

rc, out = run([ADB, "-s", DEV, "push", WS + r"\frida-server-arm64", "/data/local/tmp/frida-server-arm64"], 120)
print("[push]", rc, out.strip()[:200])
rc, out = run([ADB, "-s", DEV, "shell", "chmod 755 /data/local/tmp/frida-server-arm64; nohup /data/local/tmp/frida-server-arm64 >/dev/null 2>&1 &"], 30)
print("[start]", rc, out.strip()[:200])
time.sleep(2)
rc, out = run([ADB, "-s", DEV, "shell", "ps -A | grep frida"], 30)
print("[ps]", rc, out.strip()[:300])
rc, out = run([ADB, "-s", DEV, "shell", "netstat -tlnp 2>/dev/null | grep 27042"], 30)
print("[port]", rc, out.strip()[:300])
# frida 连接测试
rc, out = run([r"C:\Python311\python.exe"] if False else [sys.executable, "-m", "pip", "show", "frida"], 30)