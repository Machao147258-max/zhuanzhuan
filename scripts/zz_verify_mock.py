# -*- coding: utf-8 -*-
"""replay login with mock hook; verify dialog suppressed"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- current focus ---')
print(p('dumpsys window | grep -E "mCurrentFocus|mFocusedApp"'))
print('--- clear log ---')
print(p('logcat -c'))
# ensure on login type page (tap job search if needed)
p('input tap 720 1386')
time.sleep(3)
# account field
p('input tap 720 1069')
time.sleep(1)
p('input text 13800138000')
time.sleep(1)
# checkbox
p('input tap 144 1300')
time.sleep(1)
p('input keyevent 111')
time.sleep(1)
# next
p('input tap 720 1570')
time.sleep(7)
print('--- focus after next ---')
print(p('dumpsys window | grep -E "mCurrentFocus|mFocusedApp"'))
print('--- UI dump ---')
p('rm -f /data/local/tmp/ui5.xml')
p('uiautomator dump /data/local/tmp/ui5.xml')
xml = p('cat /data/local/tmp/ui5.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n)
    d = re.search(r'resource-id="([^"]*)"', n)
    txt = t.group(1) if t else ''
    rid = d.group(1) if d else ''
    if txt or rid:
        print('text=%r id=%r' % (txt, rid))
print('--- logcat dialog/402/mock ---')
out = p('logcat -d 2>/dev/null')
for ln in out.splitlines():
    low = ln.lower()
    if any(k in low for k in ['dialog', 'onprocess402', 'mock', '账号', '禁用', '402', 'lsp-u', 'simplecall']):
        print(ln[:300])