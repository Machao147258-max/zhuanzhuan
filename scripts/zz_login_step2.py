# -*- coding: utf-8 -*-
"""zhitong login: input phone, accept agreement, hit next; check dialog suppressed"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# account field
p('input tap 720 1069'); time.sleep(1.5)
p('input text 13800138000'); time.sleep(1.5)
# verify text entered
p('rm -f /data/local/tmp/ui10.xml'); p('uiautomator dump /data/local/tmp/ui10.xml')
xml = p('cat /data/local/tmp/ui10.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n); d = re.search(r'resource-id="([^"]*)"', n)
    txt = t.group(1) if t else ''; rid = d.group(1) if d else ''
    if txt or rid:
        print('text=%r id=%r' % (txt, rid))
print('--- checkbox + next ---')
p('input tap 144 1300'); time.sleep(1)
p('input keyevent 111'); time.sleep(1)
p('input tap 720 1570'); time.sleep(9)
print('--- focus ---')
print(p('dumpsys window | grep mCurrentFocus'))
print('--- ui after next ---')
p('rm -f /data/local/tmp/ui11.xml'); p('uiautomator dump /data/local/tmp/ui11.xml')
xml = p('cat /data/local/tmp/ui11.xml')
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n); d = re.search(r'resource-id="([^"]*)"', n)
    txt = t.group(1) if t else ''; rid = d.group(1) if d else ''
    if txt or rid:
        print('text=%r id=%r' % (txt, rid))
print('--- logcat 402/dialog/mock ---')
out = p('logcat -d 2>/dev/null')
hit = 0
for ln in out.splitlines():
    low = ln.lower()
    if any(k in low for k in ['onprocess402', 'dialog', 'lsp-u', 'mock', '402', '账号', '禁用', 'verif']):
        print(ln[:320]); hit += 1
        if hit > 40: break
print('--- captured tail ---')
print(p('tail -5 /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt 2>/dev/null'))