# -*- coding: utf-8 -*-
"""zhitong login flow: verify 402 dialog is suppressed by Dialog#show mock"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# assume on LoginTypeActivity; clear log, tap 我要找工作
p('logcat -c')
p('input tap 720 1386'); time.sleep(3)
print('--- focus after job search ---')
print(p('dumpsys window | grep mCurrentFocus'))
print('--- ui ---')
p('rm -f /data/local/tmp/ui9.xml'); p('uiautomator dump /data/local/tmp/ui9.xml')
xml = p('cat /data/local/tmp/ui9.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n); d = re.search(r'resource-id="([^"]*)"', n)
    txt = t.group(1) if t else ''; rid = d.group(1) if d else ''
    if txt or rid:
        print('text=%r id=%r' % (txt, rid))