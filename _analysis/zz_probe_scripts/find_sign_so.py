# -*- coding: utf-8 -*-
"""查 libsignLib + 重启 App（monkey 方式）。"""
import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', 'replace')

print('=== find sign so ===')
print(adb('shell', 'su', '-c', 'ls /data/app/~~9zPnd7SJr-lvGI9zpsXjFw==/com.wuba.zhuanzhuan-ds-bCceEsovTpZ9KDij-eQ==/lib/arm64/ | grep -i -E "sign|signlib|sec|protect"'))
print('=== force-stop + monkey start ===')
print(adb('shell', 'am', 'force-stop', 'com.wuba.zhuanzhuan'))
time.sleep(1)
print(adb('shell', 'monkey', '-p', 'com.wuba.zhuanzhuan', '-c', 'android.intent.category.LAUNCHER', '1'))
time.sleep(6)
out = adb('shell', 'ps', '-A')
for l in out.splitlines():
    if 'zhuanzhuan' in l or 'wuba' in l:
        print(l)
print('=== current activity ===')
print(adb('shell', 'dumpsys', 'activity', 'top', '-a', '2>/dev/null')[:200] if False else '')
print(adb('shell', 'dumpsys', 'window', '|', 'grep', 'mCurrentFocus'))