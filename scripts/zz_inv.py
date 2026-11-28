# -*- coding: utf-8 -*-
"""inventory: installed packages (target-like), config target structure, current foreground, zhuanzhuan process"""
import subprocess, sys, io, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(args, t=60):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def adb(cmd, t=60):
    return sh([ADB, '-s', D, 'shell', cmd], t)

out = []
log = out.append

log('=== all 3rd-party packages ===')
for ln in adb('pm list packages -3').splitlines():
    log(ln.strip())
log('=== grep target-ish ===')
for ln in adb('pm list packages | grep -E "unitepower|zhuanzhuan|zhitong|textnow|recordsms|bjs|arctic|moneylink|mail"').splitlines():
    log(ln.strip())
log('=== config targets (device) ===')
dev = json.load(open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_utf8.json', encoding='utf-8'))
tg = dev.get('targets', {})
for pkg, v in tg.items():
    log('target %s: %d hooks' % (pkg, len(v.get('hooks', []))))
    for h in v.get('hooks', []):
        log('   %s#%s params=%s action=%s' % (h.get('className'), h.get('methodName'), h.get('params'), h.get('action')))
log('=== foreground task ===')
log(adb('dumpsys activity activities | grep -E "topResumedActivity|ResumedActivity" | head -3').strip())
log('=== zhuanzhuan proc ===')
log(adb('ps -A | grep -E "zhuanzhuan|unitepower" | head -10').strip() or '(none)')
log('=== recent crash ===')
cr = adb('logcat -d -t 400 | grep -E "FATAL|AndroidRuntime|zhuanzhuan.*died|Process.*died" | tail -25')
for ln in cr.splitlines():
    log(ln[:260])

with open(os.path.join(DL, 'test2_inv.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')