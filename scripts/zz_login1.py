# -*- coding: utf-8 -*-
"""replay login: navigate to RegisterLoginActivity, input mobile, agree, next; capture logcat"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def ui(cmd, t=60):
    return p(cmd, t)

print('--- current focus ---')
print(p('dumpsys window | grep -E "mCurrentFocus|mFocusedApp"'))
print('--- clear logcat ---')
print(p('logcat -c'))
print('--- tap job search (找工作) ---')
# first dump UI to find buttons
print(p('uiautomator dump /data/local/tmp/ui.xml 2>&1; cat /data/local/tmp/ui.xml 2>/dev/null | grep -oE "text=\"[^\"]{1,20}\"" | sort -u | head -40'))