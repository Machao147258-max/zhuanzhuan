# -*- coding: utf-8 -*-
"""全盘搜索模拟器中 id58 cookie 与 ZHUANZHUAN_UNIQUE_ID_Q_OAID 存储。"""
import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=90)
    return r.stdout.decode('utf-8', 'replace')

print('=== app_webview dir ===')
print(adb('shell', 'su', '-c', 'ls -la /data/data/com.wuba.zhuanzhuan/app_webview/ 2>/dev/null'))
print('=== grep id58 in all app files (maxdepth) ===')
for pat in ['id58', 'srv_ck2', 'ZHUANZHUAN_UNIQUE_ID_Q_OAID', 'local_use_only']:
    out = adb('shell', 'su', '-c',
        f'grep -rl "{pat}" /data/data/com.wuba.zhuanzhuan/ 2>/dev/null | head -20')
    print(f'--- {pat}: {out.strip() if out.strip() else "(none)"}')
print('=== cookies db / webview ===')
print(adb('shell', 'su', '-c', 'ls -la /data/data/com.wuba.zhuanzhuan/cache/ 2>/dev/null | head'))
print(adb('shell', 'su', '-c', 'find /data/data/com.wuba.zhuanzhuan -name "*ookie*" 2>/dev/null'))