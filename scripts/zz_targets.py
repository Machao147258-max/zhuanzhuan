# -*- coding: utf-8 -*-
"""fix arg bug; check target apps presence across emulator ports"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'

def sh(args, t=40):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

ports = ['16416', '16384', '16448', '16480']
apps = ['wuba.zhuanzhuan', 'recordsms', 'recordsmsapp', 'textnow', 'money', 'link', 'jiake', 'polaris', 'beijixing', 'bjx', 'workmail', 'mail', 'lsp', 'Zygisk', 'zygisk']
for port in ports:
    ser = '127.0.0.1:' + port
    subprocess.run([ADB, 'connect', ser], capture_output=True, timeout=30)
    tag = sh([ADB, '-s', ser, 'shell', 'cat /sdcard/emulator_tag.txt 2>/dev/null']).strip()
    pl = sh([ADB, '-s', ser, 'shell', 'pm list packages 2>/dev/null']).strip()
    log('===== %s tag=%s =====' % (ser, tag))
    if not pl:
        log('  (offline or pm fail)')
        continue
    pkgs = [l.replace('package:', '') for l in pl.splitlines()]
    for p in pkgs:
        plow = p.lower()
        if any(k in plow for k in ['recordsms', 'textnow', 'money', 'polaris', 'beijixing', 'bjx', 'workmail', 'zhuanzhuan', 'jjtx', 'jiake']):
            log('  MATCH %s' % p)
    # lsposed version
    lsp = sh([ADB, '-s', ser, 'shell', 'ls /data/adb/modules/ 2>/dev/null']).strip()
    log('  modules: %s' % (lsp.replace('\n', ', ') or '(none)'))
    log('')

open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\test2_targets.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))