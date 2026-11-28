# -*- coding: utf-8 -*-
"""verify login-block hooks: check LSP hook status + trigger login entry + confirm stay on main"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

time.sleep(6)
log('focus now: ' + sh('dumpsys activity activities | grep -E "topResumedActivity|mResumedActivity" | head -3').strip())

# 1) LSP-U log: hook registration (look for JumpToLogin or hook list)
log('=== LSP-U recent log (login relevant) ===')
l = sh('logcat -d -t 2000 -s LSP-U:*')
for ln in l.splitlines():
    if any(k in ln for k in ['JumpToLogin', 'login', 'LoginActivity', 'hook', 'WebViewLogin', 'load', 'error', 'Error']):
        log(ln[:260])
log('(LSP tail count: %d)' % len(l.splitlines()))

# 2) try to force login entry: open LoginActivity DIRECTLY (bypasses static jump -> should still show)
log('=== direct am start LoginActivity (control test) ===')
log(sh('am start -n com.zhuanzhuan.login/.page.LoginActivity'))
time.sleep(4)
log('focus after direct start: ' + sh('dumpsys activity activities | grep topResumedActivity | head -2').strip())

# 3) back out, then trigger REAL login path via UI button on main page
sh('input keyevent 4')
time.sleep(2)

# dump ui to find login button
sh('uiautomator dump /data/local/tmp/ui3.xml')
log('=== ui dump login-related nodes ===')
u = sh('cat /data/local/tmp/ui3.xml 2>/dev/null')
import re
for m in re.finditer(r'text="([^"]*)"[^>]*resource-id="([^"]*)"', u):
    t, rid = m.group(1), m.group(2)
    if any(k in t for k in ['登录', '立即', '注册']) or 'login' in rid.lower():
        log('node text=%r rid=%r' % (t, rid))

with open(os.path.join(DL, 'test2_loginverify.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')