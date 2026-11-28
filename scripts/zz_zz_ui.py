# -*- coding: utf-8 -*-
"""check zhuanzhuan current UI + dialog mock registration + MOCK hits"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== current focus ===')
log(p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus|mFocusedApp"'))
log('=== LSP generic registration for Dialog ===')
ll = p('logcat -d -s LSP-U:* 2>/dev/null | grep -iE "Dialog|MOCK|FAILED|register|hook_ok" | tail -30')
log(ll if ll.strip() else '(none)')
log('=== generic category lines ===')
ll2 = p('logcat -d -s LSP-U:* 2>/dev/null | grep -iE "GenericHook.*(Dialog|AlertDialog)" | tail -20')
log(ll2 if ll2.strip() else '(none: no GenericHook log lines for Dialog yet)')
log('=== MOCK hits ===')
ll3 = p('logcat -d 2>/dev/null | grep -iE "\\[MOCK\\]|MOCK]" | tail -20')
log(ll3 if ll3.strip() else '(none)')

# uiautomator dump
p('rm -f /data/local/tmp/ui2.xml >/dev/null 2>&1')
p('uiautomator dump /data/local/tmp/ui2.xml >/dev/null 2>&1')
xml = p('cat /data/local/tmp/ui2.xml 2>/dev/null')
if len(xml) > 200:
    # extract text= and class=Dialog lines
    import re
    texts = re.findall(r'text="([^"]+)"', xml)
    log('=== UI texts ===')
    log(' | '.join([t for t in texts if t.strip()]) or '(no texts)')
    dlg = re.findall(r'class="([^"]*(?:Dialog|Popup|Toast)[^"]*)"', xml)
    log('=== UI dialogish classes ===')
    log(' | '.join(set(dlg)) or '(none)')
else:
    log('uiautomator dump too short/empty: %d bytes' % len(xml))
    log(xml[:500])

with open(os.path.join(DL, 'test2_zzdialog2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')