# -*- coding: utf-8 -*-
"""fix ns start (proper quoting), install zz 12.18.5 arm64 on 5556, launch, verify"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(args, timeout=120):
    # args: list where each element is one argument; 'shell' merges rest into one command string
    p = subprocess.run([ADB, '-s', S, 'shell'] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. ns start: pass whole command as SINGLE arg so adb sends as one line
rc, out, err = adb(['/data/local/tmp/x/ns -l 0.0.0.0:45681 > /data/local/tmp/x/ns.log 2>&1 &'])
print('ns start rc', rc, '|', out.strip(), '|', err.strip())
time.sleep(4)
rc, out, err = adb(['ps -A | grep -w ns | head -3'])
print('ns proc:', out.strip() or 'NONE')
rc, out, err = adb(['cat /data/local/tmp/x/ns.log 2>/dev/null | head -8'])
print('ns log:', out.strip() or '(empty)')
rc, out, err = adb(['cat /proc/net/tcp | grep -i ":B28F" | head -3'])
print('port 45681:', 'LISTEN' if out.strip() else 'NO')
rc, out, err = adb(['cat /data/local/tmp/x/ns.md5 2>/dev/null; md5sum /data/local/tmp/x/ns 2>/dev/null | head -1'])
print('ns md5:', out.strip()[:120])

# 2. install 12.18.5 bit64 (downgrade ok, same signature)
apk = os.path.join(wd, 'zz_12185_bit64.apk')
print()
print('installing 12.18.5 arm64:', os.path.getsize(apk))
p = subprocess.run([ADB, '-s', S, 'install', '-r', '-d', '-t', apk], capture_output=True, timeout=600)
print('install rc', p.returncode, (p.stderr or b'').decode('utf-8','ignore')[-300:], (p.stdout or b'').decode('utf-8','ignore')[-200:])

# 3. verify installed version
rc, out, err = adb(['dumpsys package com.wuba.zhuanzhuan | grep -E "versionName|versionCode|primaryCpuAbi|secondaryCpuAbi"'])
print('version abi:', out.strip())

# 4. launch
rc, out, err = adb(['am force-stop com.wuba.zhuanzhuan; am start -n com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
print('start:', out.strip()[:200])
time.sleep(10)
rc, out, err = adb(['pidof com.wuba.zhuanzhuan'])
pid = out.strip()
print('zz pid:', pid or 'NONE')
if pid:
    rc, out, err = adb(['grep -i sign /proc/%s/maps | head -12' % pid])
    print('sign maps:', out.strip()[:1200] or 'NO SIGN MAPS')