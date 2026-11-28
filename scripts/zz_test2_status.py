# -*- coding: utf-8 -*-
"""test-2 (Sandy 16416): com.wuba status, env, launchability"""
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

log('=== id ===')
log(p('id'))
log('=== arch ===')
log(p('uname -m; getprop ro.product.cpu.abilist; getprop ro.product.cpu.abi; getprop ro.hardware; getprop ro.product.model; getprop ro.zygote'))
log('=== translation libs ===')
log(p('ls -la /system/lib*/libhoudini.so /system/lib*/libndk_translation.so /system/bin/houdini* /apex/com.android.art/lib*/libndk* 2>/dev/null | head -10'))
log('=== binfmt ===')
log(p('ls /proc/sys/fs/binfmt_misc/ 2>/dev/null'))
log('=== com.wuba pkg ===')
log(p('pm path com.wuba'))
log('=== abi of installed 58 ===')
log(p('dumpsys package com.wuba | grep -E "versionName|primaryCpuAbi|secondaryCpuAbi|codePath"'))
log('=== zhuanzhuan pkg on test-2 ===')
log(p('pm path com.wuba.zhuanzhuan; dumpsys package com.wuba.zhuanzhuan | grep primaryCpuAbi'))
log('=== launch 58 (if installed) ===')
if 'com.wuba' in p('pm path com.wuba'):
    p('logcat -c')
    log(p('monkey -p com.wuba -c android.intent.category.LAUNCHER 1'))
    time.sleep(12)
    log('focus: ' + p('dumpsys window | grep mCurrentFocus'))
    cr = p('logcat -d -s AndroidRuntime:E 2>/dev/null | tail -30')
    log('crash: ' + (cr if cr.strip() else '(none)'))
log('=== lsp status ===')
log(p('tail -25 /data/local/tmp/lsp_universal/status.txt 2>/dev/null'))
log('=== config targets ===')
log(p('grep -oE "\\\"app_pkg_name\\\" *: *\\\"[^\\\"]*\\\"" /data/local/tmp/lsp_universal/config.json 2>/dev/null | sort -u'))

with open(os.path.join(DL, 'test2_status.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE', len(out), 'sections')