# -*- coding: utf-8 -*-
"""bring zhuanzhuan to foreground, dump UI, confirm no compatibility-risk dialog remains, capture MOCK hits"""
import subprocess, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

# bring zhuanzhuan to foreground via launcher activity
log('=== launch zhuanzhuan to foreground ===')
log('monkey: ' + p('monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1').splitlines()[-1] if p('monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1').strip() else '')
time.sleep(12)
log('focus: ' + p('dumpsys window 2>/dev/null | grep -iE "mCurrentFocus"'))
log('pid: ' + p('pidof com.wuba.zhuanzhuan'))

# MOCK hits since last check
ll = p('logcat -d -s LSP-U:* 2>/dev/null | grep -iE "\\[MOCK\\]" | tail -15')
log('=== MOCK hits (zhu) ===')
log(ll if ll.strip() else '(none)')

# dump UI
p('rm -f /data/local/tmp/ui3.xml >/dev/null 2>&1')
p('uiautomator dump /data/local/tmp/ui3.xml >/dev/null 2>&1')
xml = p('cat /data/local/tmp/ui3.xml 2>/dev/null')
if len(xml) > 200:
    texts = re.findall(r'text="([^"]+)"', xml)
    log('=== UI texts ===')
    log(' | '.join([t for t in texts if t.strip()]) or '(no texts)')
    classes = re.findall(r'class="([^"]*)"', xml)
    dlg = [c for c in set(classes) if 'Dialog' in c or 'Popup' in c or 'Toast' in c]
    log('=== dialogish classes ===')
    log(' | '.join(dlg) or '(none)')
else:
    log('dump empty: %d bytes' % len(xml))
    log(xml[:300])

with open(os.path.join(DL, 'test2_zzdialog3.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')