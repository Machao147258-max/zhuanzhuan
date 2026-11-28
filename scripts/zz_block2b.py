# -*- coding: utf-8 -*-
"""verify block v2: precisely locate login btn (uiautomator retry + resource-id), tap, prove MOCK_INTENT or submit conflicting evidence"""
import subprocess, sys, io, os, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(args, t=60):
    return subprocess.run(args, capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace') + subprocess.run(args, capture_output=True, timeout=t).stderr.decode('utf-8', errors='replace')

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append
log('pid before: ' + adb('pidof com.wuba.zhuanzhuan').strip())
log('top before: ' + adb('dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1').strip())

# uiautomator retry loop
u = ''
for i in range(6):
    rc = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/uix2.xml'], capture_output=True, timeout=90).returncode
    log('dump try %d rc=%d' % (i, rc))
    u = adb('cat /data/local/tmp/uix2.xml 2>/dev/null')
    if '立即登录' in u or 'ffp' in u:
        break
    time.sleep(2)

btn = None
# 1) resource-id ffp
m = re.search(r'resource-id="com\.wuba\.zhuanzhuan:id/(?:ffp|login[^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if not m:
    m = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*resource-id="com\.wuba\.zhuanzhuan:id/(?:ffp|login[^"]*)"', u)
if not m:
    # 2) text-based
    m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u) or re.search(r'text="登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups()); btn = ((x1+x2)//2, (y1+y2)//2, 'exact')
    log('BTN exact at %d,%d (%s)' % (btn[0], btn[1], u[m.start()-80:m.start()+30].replace('\n', ' ')[:120]))
else:
    log('no exact btn; uix len=%d' % len(u))
    log(u[:1200])

# click: exact if found else staged fallbacks
def tap(x, y):
    subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (x, y)], capture_output=True, timeout=60)

if btn:
    tap(btn[0], btn[1])
else:
    for (x, y, tag) in [(1217, 2138, 'fallback_a'), (540, 1700, 'fallback_b'), (700, 1800, 'fallback_c')]:
        log('trying %s (%d,%d)' % (tag, x, y))
        tap(x, y); time.sleep(3)
        t = adb('dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1').strip()
        log('  top: ' + t)
        if 'LoginActivity' in t:
            log('  !! LoginActivity appeared via %s' % tag)
            # press back to restore
            subprocess.run([ADB, '-s', D, 'shell', 'input keyevent 4'], capture_output=True, timeout=60); time.sleep(2)
            break

time.sleep(3)
log('top final: ' + adb('dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1').strip())
log('=== harness: count LoginActivity onCreate + MOCK_INTENT ===')
l = adb('logcat -d -t 4000 -s LSP-U:*')
lines = l.splitlines()
mi = [x for x in lines if 'MOCK_INTENT' in x]
lc = [x for x in lines if 'LoginActivity#onCreate' in x]
lp = [x for x in lines if 'LoginActivity' in x and ('onCreate' in x or 'onResume' in x)]
log('MOCK_INTENT hits: %d' % len(mi))
for x in mi[-6:]: log('  ' + x[:250])
log('LoginActivity lifecycle hits: %d' % len(lc))
for x in lc[-6:]: log('  ' + x[:250])
log('ALL LoginActivity lines: %d' % len(lp))
for x in lp[-8:]: log('  ' + x[:250])
log('(total LSP %d)' % len(lines))
with open(os.path.join(DL, 'test2_block_v2b.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')