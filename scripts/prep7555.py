# -*- coding: utf-8 -*-
"""下载 arm64 frida-server + 查 7555 转转版本/进程"""
import subprocess, sys, os, urllib.request, lzma
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

# frida-server arm64
url = "https://github.com/frida/frida/releases/download/17.11.0/frida-server-17.11.0-android-arm64.xz"
dst = os.path.join(WS, "frida-server-arm64")
if os.path.exists(dst) and os.path.getsize(dst) > 1000000:
    print("arm64 frida-server exists", os.path.getsize(dst))
else:
    try:
        urllib.request.urlretrieve(url, dst + ".xz")
        data = lzma.open(dst + ".xz").read()
        open(dst, 'wb').write(data)
        print("arm64 frida-server OK", len(data))
    except Exception as e:
        print("dl fail", type(e).__name__, e)

ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
DEV = "127.0.0.1:7555"
def sh(cmd):
    r = subprocess.run([ADB, "-s", DEV, "shell", cmd], capture_output=True, timeout=30)
    return (r.stdout + r.stderr).decode('utf-8', errors='replace')

print("== 转转版本 ==")
print(sh("dumpsys package com.wuba.zhuanzhuan | grep -E 'versionName|versionCode' | head -2")[:200])
print("== 转转进程 ==")
print(sh("ps -A | grep -i zhuan")[:300])
print("== app 签名 ==")
print(sh("dumpsys package com.wuba.zhuanzhuan | grep -E 'signatures|debuggable|flags=' | head -6")[:400])