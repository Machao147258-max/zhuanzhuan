# -*- coding: utf-8 -*-
"""fill mobile + checkbox + next; capture logcat LSP-U NetCap"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print(p('logcat -c'))
# tap account field
p('input tap 720 1069')
time.sleep(1)
p('input text 13800138000')
time.sleep(1)
# checkbox
p('input tap 144 1300')
time.sleep(1)
# hide keyboard then next
p('input keyevent 111')
time.sleep(1)
p('input tap 720 1570')
time.sleep(7)
print('--- focus ---')
print(p('dumpsys window | grep -E "mCurrentFocus|mFocusedApp"'))
print('--- UI dump (expected RegisterLoginSecondActivity + dialog) ---')
p('rm -f /data/local/tmp/ui4.xml')
p('uiautomator dump /data/local/tmp/ui4.xml')
xml = p('cat /data/local/tmp/ui4.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n)
    d = re.search(r'resource-id="([^"]*)"', n)
    txt = t.group(1) if t else ''
    rid = d.group(1) if d else ''
    if txt or rid:
        print('text=%r id=%r' % (txt, rid))
print('--- logcat LSP-U ---')
print(p('logcat -d -s LSP-U:* 2>/dev/null | tail -60'))