# -*- coding: utf-8 -*-
"""retry with correct component: com.wuba.zhuanzhuan/com.zhuanzhuan.login.page.LoginActivity"""
import subprocess, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

# 1) correct direct start
log('=== direct am start (correct component) ===')
log(sh('am start -n com.wuba.zhuanzhuan/com.zhuanzhuan.login.page.LoginActivity'))
time.sleep(5)
log('focus: ' + sh('dumpsys window windows | grep -E "mCurrentFocus|mFocusedApp" | head -3').strip())
log('topResumed: ' + sh('dumpsys activity activities | grep topResumedActivity | head -2').strip())

# if directly started -> LoginActivity visible means hooks can't block direct launch (expected, they block jump methods)
# now back to main
sh('input keyevent 4')
time.sleep(2)
log('after back: ' + sh('dumpsys window windows | grep mCurrentFocus | head -2').strip())

# 2) UI dump for login button
r = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/ui4.xml'], capture_output=True, timeout=60)
log('uiautomator: ' + (r.stdout + r.stderr).decode('utf-8', errors='replace').strip()[-200:])
u = sh('cat /data/local/tmp/ui4.xml 2>/dev/null')
log('ui len: %d' % len(u))
seen = set()
for m in re.finditer(r'text="([^"]*)"[^>]*resource-id="([^"]*)"[^>]*class="([^"]*)"[^>]*bounds="([^"]*)"', u):
    t, rid, cls, b = m.group(1), m.group(2), m.group(3), m.group(4)
    if t and t not in seen:
        seen.add(t)
        log('  text=%r rid=%r cls=%s b=%s' % (t, rid, cls.split('.')[-1], b))

with open(os.path.join(DL, 'test2_loginverify2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')