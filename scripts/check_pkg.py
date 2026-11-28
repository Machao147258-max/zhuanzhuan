import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
def adb(addr, *args):
    r = subprocess.run([ADB, '-s', addr, 'shell', *args], capture_output=True, text=False, timeout=60)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = adb('127.0.0.1:16416', 'pm list packages -3')
print('=== all 3rd-party pkgs (16416) ===')
for l in out.splitlines():
    if l.startswith('package:'):
        print(l)
print()
print('=== zhuanzhuan check ===')
print(adb('127.0.0.1:16416', 'pm path com.wuba.zhuanzhuan 2>&1'))
print(adb('127.0.0.1:16416', 'pm path com.wuba 2>&1'))
print('=== wuba package: what apk? ===')
print(adb('127.0.0.1:16416', 'dumpsys package com.wuba | grep -E "codePath|versionName|versionCode|targetSdk" | head -6'))