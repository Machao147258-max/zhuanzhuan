# -*- coding: utf-8 -*-
"""启动 nosuke frida server + 检查 App 路径；hook 准备。"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', 'replace')

print(adb('forward', 'tcp:45681', 'tcp:45681'))
print('=== start_ns.sh ===')
print(adb('shell', 'su', '-c', 'cat /data/local/tmp/x/start_ns.sh 2>/dev/null'))
print('=== run ns ===')
print(adb('shell', 'su', '-c', 'sh /data/local/tmp/x/start_ns.sh'))
import time
time.sleep(1)
print('=== ps ===')
print(adb('shell', 'ps', '-A'))
print('=== app path ===')
print(adb('shell', 'pm', 'path', 'com.wuba.zhuanzhuan'))