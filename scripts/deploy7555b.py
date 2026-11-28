# -*- coding: utf-8 -*-
"""7555: 用 x86_64 frida-server 17.11.0 部署（主 ABI=x86_64）"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

def run(args, timeout=90):
    r = subprocess.run(args, capture_output=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).decode('utf-8', errors='replace')

# 确认 uname 与 ABI 证据
rc, out = run([ADB, "-s", DEV, "shell", "uname -m; getprop ro.product.cpu.abi; file /data/local/tmp/frida-server 2>&1"], 30)
print("[env]", rc, out.strip()[:300])

# push x86_64 server
rc, out = run([ADB, "-s", DEV, "push", WS + r"\frida-server", "/data/local/tmp/fs64"], 120)
print("[push]", rc, out.strip()[:200])
rc, out = run([ADB, "-s", DEV, "shell", "chmod 755 /data/local/tmp/fs64"], 30)
print("[chmod]", rc, out.strip()[:200])

# 先确认是否有旧 frida 残留，杀掉
rc, out = run([ADB, "-s", DEV, "shell", "pkill -9 frida; pkill -9 fs64; pkill -9 frida-server-arm64; sleep 1; ps -A | grep -iE 'frida|fs64' ; echo CLEAN"], 30)
print("[clean]", rc, out.strip()[:300])

# 启动
rc, out = run([ADB, "-s", DEV, "shell", "nohup /data/local/tmp/fs64 -l 127.0.0.1:27042 >/dev/null 2>&1 &"], 30)
time.sleep(3)
rc, out = run([ADB, "-s", DEV, "shell", "ps -A | grep -i fs64"], 30)
print("[ps]", rc, out.strip()[:300])

# frida CLI 连接验证（使用本机 frida）
rc, out = run([sys.executable, "-c", "import frida; dev=frida.get_device_manager().add_remote_device('127.0.0.1:27042'); print(dev.name); print([p.pid for p in dev.enumerate_processes() if 'zhuan' in p.name.lower()][:5])"], 60)
print("[frida-connect]", rc, out.strip()[:400])