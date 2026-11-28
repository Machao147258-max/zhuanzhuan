# -*- coding: utf-8 -*-
"""tap login with retries, harvest startActivity stack + check JumpToLogin mock registration"""
import subprocess, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(args, t=60):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def adb(cmd, t=60):
    return sh([ADB, '-s', D, 'shell', cmd], t)

out = []
log = out.append

log('focus: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# clear logcat for clean capture
adb('logcat -c')
time.sleep(1)

# try dump up to 3 times
u = ''
for i in range(3):
    rc = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/uiz.xml'], capture_output=True, timeout=90).returncode
    log('dump try %d rc=%d' % (i, rc))
    u = adb('cat /data/local/tmp/uiz.xml 2>/dev/null')
    if u.strip():
        break
    time.sleep(3)

m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups()); cx, cy = (x1+x2)//2, (y1+y2)//2
    log('tap login (%d,%d)' % (cx, cy))
    subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
    time.sleep(9)
    log('after tap: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())
else:
    # fallback: fixed coordinate from earlier session [1071,2084][1363,2192] center (1217,2138)
    log('login btn not in dump; use known coords (1217,2138)')
    subprocess.run([ADB, '-s', D, 'shell', 'input tap 1217 2138'], capture_output=True, timeout=60)
    time.sleep(9)
    log('after tap: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())
    if 'LoginActivity' not in adb('dumpsys activity activities | grep topResumedActivity | head -1'):
        log('UI sample from dump:')
        for mm in re.finditer(r'text="([^"]{2,40})"', u[:20000]):
            log('  %r' % mm.group(1))

# harvest ALL LSP-U lines now (registration + runtime)
log('=== LSP-U full harvest ===')
l = adb('logcat -d -t 6000 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    ll = ln[:320]
    if any(k in ll for k in ['startActivity', 'onCreate', 'onResume', 'JumpToLogin', 'jumpToLogin', 'FAILED', 'param class', 'registered', 'LoginActivity', 'Stack']):
        log(ll); cnt += 1
        if cnt > 120: break
log('(total LSP lines %d, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_observe4.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')