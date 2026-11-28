# -*- coding: utf-8 -*-
"""获取完整崩溃堆栈。"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', 'replace')

print('=== AndroidRuntime full ===')
print(adb('shell', 'logcat', '-d', 'AndroidRuntime:E', '*:S')[-4000:])
print('=== FATAL/ANR search ===')
print(adb('shell', 'logcat', '-d', '-s', 'AndroidRuntime', 'DEBUG')[-3000:])
print('=== app still alive? ===')
print(adb('shell', 'ps', '-A')[:0])
out = adb('shell', 'ps', '-A')
for l in out.splitlines():
    if 'zhuanzhuan' in l or 'wuba' in l:
        print(l)