# -*- coding: utf-8 -*-
"""test-2: enable com.wuba, launch, capture incompatible-dialog UI + logcat"""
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

log('=== enable com.wuba ===')
log(p('pm enable com.wuba'))
log('=== resolve launcher after enable ===')
log(p('cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER com.wuba'))
log('=== launch ===')
p('logcat -c')
log(p('monkey -p com.wuba -c android.intent.category.LAUNCHER 1'))
time.sleep(15)
log('=== focus ===')
log(p('dumpsys window 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -5'))
log('=== wuba process ===')
log(p('ps -A | grep -i wuba | grep -v zhuanzhuan'))
log('=== crash? ===')
log(p('logcat -d -s AndroidRuntime:E 2>/dev/null | tail -25'))
log('=== ui dump ===')
log(p('rm -f /data/local/tmp/ui.xml; uiautomator dump /data/local/tmp/ui.xml 2>&1; cat /data/local/tmp/ui.xml 2>/dev/null | head -c 4000'))

with open(os.path.join(DL, 'test2_launch58.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')