# -*- coding: utf-8 -*-
"""test-2: com.wuba apk entity, packages.xml record, current screen full dump, network for downloads"""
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

log('=== /data/app wuba dirs ===')
log(p('ls -laR /data/app/ 2>/dev/null | grep -B2 -A6 -i wuba | head -60'))
log('=== apk files on device (58) ===')
log(p('find / -name "*.apk" -o -name "*wuba*" 2>/dev/null | grep -viE "framework|media|system/framework" | head -30'))
log('=== packages.xml wuba record ===')
log(p('cat /data/system/packages.xml 2>/dev/null | grep -iE "com.wuba" | head'))
log('=== pm list disabled ===')
log(p('pm list packages -d | grep -i wuba'))
log('=== current focus ===')
log(p('dumpsys window 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -4'))
log('=== full ui dump (find dialog) ===')
log(p('rm -f /data/local/tmp/ui2.xml; uiautomator dump /data/local/tmp/ui2.xml; cat /data/local/tmp/ui2.xml 2>/dev/null | grep -oE "text=\"[^\"]+\"|class=\"[^\"]*[Dd]ialog[^\"]*\"|package=\"[^\"]+\"" | sort | uniq -c | head -60'))
log('=== test-2 arch ===')
log(p('uname -m; getprop ro.product.cpu.abilist; getprop ro.product.cpu.abi; getprop ro.zygote; getprop ro.hardware'))
log('=== net check from device ===')
log(p('timeout 5 sh -c "echo > /dev/tcp/203.0.113.1/80" 2>&1; echo rc=$?'))
log(p('dumpsys package com.wuba.zhuanzhuan | grep -E "primaryCpuAbi|versionName"'))

with open(os.path.join(DL, 'test2_wuba2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')