# -*- coding: utf-8 -*-
"""部署 frida-server 到 MuMu 测试-1 并启动；随后安装转转 APK"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:16480"
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_official_1219.apk"

def run(args, timeout=120):
    r = subprocess.run(args, capture_output=True, timeout=timeout)
    return r.returncode, r.stdout.decode('utf-8', errors='replace'), r.stderr.decode('utf-8', errors='replace')

# 1) push frida-server
rc, out, err = run([ADB, "-s", DEV, "push", WS + r"\frida-server", "/data/local/tmp/frida-server"], 120)
print("[push]", rc, (out+err).strip()[:300])
rc, out, err = run([ADB, "-s", DEV, "shell", "su -c 'chmod 755 /data/local/tmp/frida-server'"], 30)
print("[chmod]", rc, (out+err).strip()[:200])

# 2) 启动 frida-server（root，后台）
rc, out, err = run([ADB, "-s", DEV, "shell", "su -c 'nohup /data/local/tmp/frida-server >/dev/null 2>&1 &'"], 30)
print("[start]", rc, (out+err).strip()[:200])
time.sleep(2)
rc, out, err = run([ADB, "-s", DEV, "shell", "ps -A | grep -i frida"], 30)
print("[ps]", rc, (out+err).strip()[:300])
rc, out, err = run([ADB, "-s", DEV, "shell", "su -c 'netstat -tlnp 2>/dev/null | grep 27042'"], 30)
print("[port]", rc, (out+err).strip()[:300])