# -*- coding: utf-8 -*-
"""启动 App 并查看 logcat 崩溃日志。"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', 'replace')

print('=== clear logcat ===')
print(adb('shell', 'logcat', '-c'))
print('=== start ===')
print(adb('shell', 'monkey', '-p', 'com.wuba.zhuanzhuan', '-c', 'android.intent.category.LAUNCHER', '1'))
time.sleep(8)
print('=== proc ===')
out = adb('shell', 'ps', '-A')
for l in out.splitlines():
    if 'zhuanzhuan' in l or 'wuba' in l:
        print(l)
print('=== focus ===')
print(adb('shell', 'dumpsys', 'window', '|', 'grep', 'mCurrentFocus'))
print('=== crash/err log ===')
print(adb('shell', 'logcat', '-d', '-t', '150', 'AndroidRuntime:E', '*:S'))