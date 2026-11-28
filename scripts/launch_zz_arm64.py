# -*- coding: utf-8 -*-
"""launch zz on test-2 and verify process alive"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def run(args, timeout=120):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# version info
rc, out, err = run(['shell', 'dumpsys package com.wuba.zhuanzhuan | grep -E "versionName|versionCode|primaryCpuAbi|secondaryCpuAbi" | head -6'])
print('version:', out)

# launch main activity (resolve first)
rc, out, err = run(['shell', 'cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan | tail -1'])
print('launcher:', out.strip())

launcher = out.strip().split()[-1] if out.strip() else 'com.wuba.zhuanzhuan/.activity.MainActivity'
rc, out, err = run(['shell', f'am start -n {launcher}'], timeout=60)
print('am start:', out, err)

time.sleep(8)
rc, out, err = run(['shell', 'ps -A | grep wuba'], timeout=30)
print('process alive?')
print(out if out.strip() else '  NO PROCESS')

rc, out, err = run(['shell', 'dumpsys activity processes | grep -A2 wuba | head -8'], timeout=30)
print('activity proc:', out[:400])