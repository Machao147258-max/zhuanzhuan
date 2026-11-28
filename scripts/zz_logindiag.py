# -*- coding: utf-8 -*-
"""diagnose current login dialog/activity state on zhuanzhuan"""
import subprocess, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== focus ===')
log(p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus|mFocusedApp"'))
log('=== task/activity stack top ===')
log(p('dumpsys activity activities 2>/dev/null | grep -iE "ResumedActivity|topResumedActivity|mResumedActivity|zhuanzhuan.*Activity|Hist.*zhuanzhuan" | head -20'))

log('=== pid ===')
log(p('pidof com.wuba.zhuanzhuan'))

log('=== UI texts + dialogish + login ===')
p('rm -f /data/local/tmp/ui6.xml >/dev/null 2>&1')
p('uiautomator dump /data/local/tmp/ui6.xml >/dev/null 2>&1')
xml = p('cat /data/local/tmp/ui6.xml 2>/dev/null')
if len(xml) > 200:
    texts = re.findall(r'text="([^"]+)"', xml)
    log('texts: ' + (' | '.join([t for t in texts if t.strip()][:40]) or '(no texts)'))
    classes = re.findall(r'class="([^"]*)"', xml)
    dlg = [c for c in set(classes) if 'ialog' in c or 'popup' in c.lower() or 'Popup' in c]
    log('dialogish classes: ' + (' | '.join(sorted(set(dlg))) or '(none)'))
else:
    log('dump empty: %d' % len(xml))

log('=== recent MOCK hits (did Dialog mock fire?) ===')
ll = p('logcat -d -s LSP-U:* 2>/dev/null | grep -E "\\[MOCK\\]|AlertDialog" | tail -20')
log(ll if ll.strip() else '(none)')

with open(os.path.join(DL, 'test2_login_diag.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')