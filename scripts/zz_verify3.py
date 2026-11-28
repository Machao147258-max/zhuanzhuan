# -*- coding: utf-8 -*-
"""wait for main page, check LSP-U hook registration logs, then tap login button"""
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

# wait up to 40s for MainActivity
for i in range(8):
    f = sh('dumpsys activity activities | grep topResumedActivity | head -1').strip()
    log('wait %d focus: %s' % (i*5, f))
    if 'MainActivity' in f:
        break
    time.sleep(5)

# check hook registration logs (LSP-U prints loaded hooks at startup)
log('=== LSP-U config/hook load logs ===')
l = sh('logcat -d -t 4000 -s LSP-U:*')
reg = [ln for ln in l.splitlines() if any(k in ln for k in ['JumpToLoginActivity', 'WebViewLoginHelper', 'config', 'Config', 'hook-', 'Hooker', 'register', 'REGISTER', 'LoginActivity'])]
for ln in reg[:40]:
    log(ln[:260])

# dump main ui
r = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/ui7.xml'], capture_output=True, timeout=60)
log('dump rc: ' + str(r.returncode))
u = sh('cat /data/local/tmp/ui7.xml 2>/dev/null')
log('ui len: %d' % len(u))
m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups())
    cx, cy = (x1+x2)//2, (y1+y2)//2
    log('立即登录 at (%d,%d)' % (cx, cy))
    r = subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
    log('tap rc=' + str(r.returncode))
    time.sleep(8)
    log('after tap: ' + sh('dumpsys activity activities | grep topResumedActivity | head -1').strip())
    log('mCurrentFocus: ' + sh('dumpsys window windows | grep mCurrentFocus | head -1').strip())
else:
    log('no 立即登录; texts:')
    for mm in re.finditer(r'text="([^"]{2,30})"', u[:20000]):
        log('  %r' % mm.group(1))

with open(os.path.join(DL, 'test2_verify3.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')