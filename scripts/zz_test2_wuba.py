# -*- coding: utf-8 -*-
"""test-2: exact com.wuba package state, all wuba pkgs, launch attempt"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== all wuba pkgs ===')
log(p('pm list packages | grep -i wuba'))
log('=== com.wuba exact ===')
log(p('pm path com.wuba; echo rc=$?'))
log('=== dumpsys wuba ===')
log(p('dumpsys package com.wuba 2>/dev/null | grep -E "versionName|primaryCpuAbi|codePath|flags|enabled" | head -20'))
log('=== data dirs ===')
log(p('ls -la /data/user/0/ 2>/dev/null | grep -i wuba; ls -la /data/app/ 2>/dev/null | grep -i wuba'))
log('=== activities of com.wuba (from package.xml) ===')
log(p('cat /data/system/packages.xml 2>/dev/null | grep -A2 -B2 "com.wuba\"" | head -30'))
log('=== launcher intent ===')
log(p('cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER com.wuba 2>/dev/null'))
log('=== 58 related processes ===')
log(p('ps -A | grep -iE "wuba|58" | head'))

with open(os.path.join(DL, 'test2_wuba.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')