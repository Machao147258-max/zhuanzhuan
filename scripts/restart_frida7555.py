# -*- coding: utf-8 -*-
"""重启 7555 frida-server 为 17.11.0 arm64"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def run(args, timeout=60):
    r = subprocess.run(args, capture_output=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).decode('utf-8', errors='replace')

rc, out = run([ADB, "-s", DEV, "shell", "pkill -9 frida-server; pkill -9 frida-server-16; pkill -9 frida-server-arm64; sleep 1; ps -A | grep -i frida; echo DONE"], 30)
print("[kill]", rc, out.strip()[:300])

rc, out = run([ADB, "-s", DEV, "shell", "nohup /data/local/tmp/frida-server-arm64 >/dev/null 2>&1 &"], 30)
time.sleep(3)
rc, out = run([ADB, "-s", DEV, "shell", "ps -A | grep -i frida"], 30)
print("[ps-new]", rc, out.strip()[:300])
rc, out = run([ADB, "-s", DEV, "shell", "cat /proc/net/tcp 2>/dev/null | grep 699C"], 30)  # 699C=27042 hex
print("[27042]", out.strip()[:300])