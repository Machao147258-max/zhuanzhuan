# -*- coding: utf-8 -*-
"""bring zhuanzhuan to front, tap 立即登录 on main page, verify hook blocks LoginActivity"""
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

# bring zhuanzhuan to front via launcher intent (start activity from recent not reliable; use monkey)
r = subprocess.run([ADB, '-s', D, 'shell', 'monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1'], capture_output=True, timeout=90)
log('monkey: ' + (r.stdout + r.stderr).decode('utf-8', errors='replace')[-150:])
time.sleep(6)
log('focus: ' + sh('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# dump ui to confirm main page
r = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/ui5.xml'], capture_output=True, timeout=60)
log('dump: ' + (r.stdout + r.stderr).decode('utf-8', errors='replace').strip()[-120:])
u = sh('cat /data/local/tmp/ui5.xml 2>/dev/null')
# find 立即登录 bounds
m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups())
    cx, cy = (x1+x2)//2, (y1+y2)//2
    log('立即登录 at center (%d,%d)' % (cx, cy))
    r = subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
    log('tap rc: ' + str(r.returncode))
    time.sleep(7)
    log('after tap: ' + sh('dumpsys activity activities | grep topResumedActivity | head -1').strip())
    log('focus: ' + sh('dumpsys window windows | grep mCurrentFocus | head -1').strip())
else:
    log('立即登录 NOT FOUND on main page; current ui text sample:')
    for mm in re.finditer(r'text="([^"]{2,30})"', u):
        log('  %r' % mm.group(1))
    # maybe already on an inner page; press back a few times then re-dump
    sh('input keyevent 4'); time.sleep(2); sh('input keyevent 4'); time.sleep(2)
    r = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/ui6.xml'], capture_output=True, timeout=60)
    u = sh('cat /data/local/tmp/ui6.xml 2>/dev/null')
    m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
    if m:
        x1, y1, x2, y2 = map(int, m.groups())
        cx, cy = (x1+x2)//2, (y1+y2)//2
        log('retry 立即登录 at (%d,%d)' % (cx, cy))
        r = subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
        time.sleep(7)
        log('after tap retry: ' + sh('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# LSP-U logs for jump hooks
log('=== LSP-U jump/login logs ===')
l = sh('logcat -d -t 800 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    if any(k in ln for k in ['Jump', 'jump', 'Login', 'login', 'Web', 'validate', 'hook']):
        log(ln[:240]); cnt += 1
        if cnt > 30: break
log('(lsp examined %d, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_verify_front.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')