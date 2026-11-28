# -*- coding: utf-8 -*-
"""restart app with observation config, tap login, capture LSP-U logs (fixed arg passing)"""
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

adb('logcat -c')
adb('am force-stop com.wuba.zhuanzhuan')
time.sleep(2)
log('monkey: ' + sh([ADB, '-s', D, 'shell', 'monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1'])[-120:].strip())
time.sleep(12)

f = ''
for i in range(10):
    f = adb('dumpsys activity activities | grep topResumedActivity | head -1').strip()
    log('wait %02d: %s' % (i*5, f))
    if 'MainActivity' in f:
        break
    time.sleep(5)
log('pid: ' + adb('pidof com.wuba.zhuanzhuan').strip())

log('dump rc: ' + str(subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/uiy.xml'], capture_output=True, timeout=60).returncode))
u = adb('cat /data/local/tmp/uiy.xml 2>/dev/null')
m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups()); cx, cy = (x1+x2)//2, (y1+y2)//2
    log('tap login btn (%d,%d)' % (cx, cy))
    subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
    time.sleep(8)
    log('after tap: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())
else:
    log('login btn NOT FOUND; texts:')
    for mm in re.finditer(r'text="([^"]{2,30})"', u[:15000]):
        log('  %r' % mm.group(1))

log('=== LSP-U logs ===')
l = adb('logcat -d -t 4000 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    ll = ln[:300]
    if any(k in ll for k in ['startActivity', 'onCreate', 'JumpToLogin', 'jumpToLogin', 'LoginActivity', 'Intent', 'Hooked', 'hook', 'Mock', 'mock', 'WebView']):
        log(ll); cnt += 1
        if cnt > 80: break
log('(examined %d lines, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_observe2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')