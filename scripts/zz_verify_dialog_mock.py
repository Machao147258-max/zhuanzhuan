# -*- coding: utf-8 -*-
"""replay login with Dialog#show mock; verify no dialog appears"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- focus ---')
print(p('dumpsys window | grep mCurrentFocus'))
# clear logs for clean capture
p('logcat -c')
# tap "我要找工作" to ensure on login page
p('input tap 720 1386'); time.sleep(3)
# account
p('input tap 720 1069'); time.sleep(1)
p('input text 13800138000'); time.sleep(1)
# protocol checkbox
p('input tap 144 1300'); time.sleep(1)
p('input keyevent 111'); time.sleep(1)
# next button
p('input tap 720 1570'); time.sleep(8)
print('--- focus after next ---')
print(p('dumpsys window | grep mCurrentFocus'))
print('--- UI dump ---')
p('rm -f /data/local/tmp/ui7.xml')
p('uiautomator dump /data/local/tmp/ui7.xml')
xml = p('cat /data/local/tmp/ui7.xml')
shown = []
for m in re.finditer(r'<node[^>]*/?>', xml):
    n = m.group(0)
    t = re.search(r'text="([^"]*)"', n)
    d = re.search(r'resource-id="([^"]*)"', n)
    txt = t.group(1) if t else ''
    rid = d.group(1) if d else ''
    if txt or rid:
        shown.append('text=%r id=%r' % (txt, rid))
print('\n'.join(shown[:60]))
print('--- logcat: Dialog.show calls (should be NONE from app since mocked) ---')
out = p('logcat -d 2>/dev/null')
cnt = 0
for ln in out.splitlines():
    low = ln.lower()
    if 'lsp-u' in low and ('dialog' in low or 'onprocess402' in low or 'mock' in low):
        print(ln[:300]); cnt += 1
print('--- dialog-related lines:', cnt)