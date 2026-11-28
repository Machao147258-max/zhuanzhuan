# -*- coding: utf-8 -*-
"""全盘 dump 转转 App 数据：找 Cookie(id58/srv_ck2)、zztk(local_use_only_value)、token 等。"""
import subprocess, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(*a):
    r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(a), capture_output=True, timeout=90)
    return r.stdout.decode('utf-8', 'replace')

print('=== prefs 全部 ===')
print(adb('shell', 'su', '-c', 'ls -la /data/data/com.wuba.zhuanzhuan/shared_prefs/'))
print('=== grep id58/srv_ck2/local_use_only/zztk 在 prefs ===')
for pat in ['id58', 'srv_ck2', 'local_use_only', 'zztk', 'ZZTK', 'cookie']:
    out = adb('shell', 'su', '-c', f'grep -rl "{pat}" /data/data/com.wuba.zhuanzhuan/shared_prefs/ 2>/dev/null')
    print(f'-- {pat}: {out.strip() if out.strip() else "(none)"}')
print('=== databases ===')
print(adb('shell', 'su', '-c', 'ls -la /data/data/com.wuba.zhuanzhuan/databases/ 2>/dev/null'))
print('=== files 顶层 ===')
print(adb('shell', 'su', '-c', 'ls -la /data/data/com.wuba.zhuanzhuan/files/ 2>/dev/null'))