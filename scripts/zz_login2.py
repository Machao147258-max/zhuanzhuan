# -*- coding: utf-8 -*-
"""tap job search -> dump next page"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

p('input tap 720 1386')
time.sleep(3)
p('rm -f /data/local/tmp/ui2.xml')
print(p('uiautomator dump /data/local/tmp/ui2.xml'))
xml = p('cat /data/local/tmp/ui2.xml')
import re
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n)
    d = re.search(r'resource-id="([^"]*)"', n)
    b = re.search(r'bounds="([^"]*)"', n)
    txt = t.group(1) if t else ''
    rid = d.group(1) if d else ''
    bds = b.group(1) if b else ''
    if txt or rid:
        print('text=%r id=%r bounds=%s' % (txt, rid, bds))