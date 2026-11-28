# -*- coding: utf-8 -*-
"""pull ALL LSP-U startup logs: check GenericHook install status for JumpToLoginActivity / param parse / FAILED"""
import subprocess, sys, io, os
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

# ALL LSP-U lines in buffer
l = adb('logcat -d -s LSP-U:*')
lines = l.splitlines()
log('total LSP-U lines: %d' % len(lines))

# show everything containing install/param/FAILED/Jump/generic/Vector/error
keys = ['Jump', 'param', 'FAIL', 'install', 'generic', 'Generic', 'Vector', 'error', 'Error', 'block', 'mock', 'Mock', 'sign', 'Signature', 'config', 'Config']
shown = 0
for ln in lines:
    if any(k in ln for k in keys):
        log(ln[:300]); shown += 1
        if shown > 120:
            log('...truncated')
            break

# also check LSP-U captured log file for install msgs
log('=== lsp captured tail (install section) ===')
cl = adb('grep -a -i -E "install|param|FAIL|JumpToLogin" /data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt 2>/dev/null | tail -40')
for ln in cl.splitlines():
    log(ln[:280])

with open(os.path.join(DL, 'test2_install.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')