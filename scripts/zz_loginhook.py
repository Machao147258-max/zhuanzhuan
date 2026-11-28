# -*- coding: utf-8 -*-
"""1) back out of LoginActivity to MainActivity; 2) capture launch source (logcat startActivity) + enable static factory discovery"""
import subprocess, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

# back out
log('=== press BACK ===')
log(p('input keyevent 4'))
time.sleep(3)
log('focus after back: ' + p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus"'))
log('resumed after back: ' + p('dumpsys activity activities 2>/dev/null | grep -E "topResumedActivity"'))

# capture any LoginActivity start source in recent logcat
log('=== recent LoginActivity launch refs ===')
ll = p('logcat -d -t 800 2>/dev/null | grep -iE "LoginActivity|login.page" | tail -15')
log(ll if ll.strip() else '(none)')

# find apk path
log('=== apk path ===')
log(p('pm path com.wuba.zhuanzhuan'))

with open(os.path.join(DL, 'test2_loginhook.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')