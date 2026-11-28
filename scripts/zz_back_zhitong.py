# -*- coding: utf-8 -*-
"""go back to zhitong: force-stop zhitong, launch, verify 402 dialog suppressed by Dialog#show mock"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
PKG = 'net.unitepower.zhitong'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# 1. ensure zhitong priority: force-stop zhuanzhuan (it stole focus), restart zhitong
print('--- focus before ---')
print(p('dumpsys window | grep mCurrentFocus'))
print('--- force-stop zhuanzhuan + zhitong ---')
print(p('am force-stop com.wuba.zhuanzhuan'))
print(p(f'am force-stop {PKG}'))
time.sleep(2)
p('logcat -c')
print('--- launch zhitong ---')
print(p(f'monkey -p {PKG} -c android.intent.category.LAUNCHER 1'))
time.sleep(10)
print('--- focus ---')
print(p('dumpsys window | grep mCurrentFocus'))
print('--- ui dump home ---')
p('rm -f /data/local/tmp/ui8.xml')
p('uiautomator dump /data/local/tmp/ui8.xml')
xml = p('cat /data/local/tmp/ui8.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n)
    d = re.search(r'resource-id="([^"]*)"', n)
    txt = t.group(1) if t else ''
    rid = d.group(1) if d else ''
    if txt or rid:
        print('text=%r id=%r' % (txt, rid))