# -*- coding: utf-8 -*-
"""harvest logcat lsp hooks"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=90):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
raw = adb('logcat -d -t 8000 2>&1')
out.append('total logcat lines: %d' % len(raw.splitlines()))
kw = ['LSP', 'GenericHook', 'getString', 'SharedPrefs', 'HOOK', 'MOCK', 'unitepower', 'zhitong', 'register']
lines = raw.splitlines()
hit = [l for l in lines if any(k.lower() in l.lower() for k in kw)]
out.append('filtered lines: %d' % len(hit))
out.extend(hit[-300:])

with open(os.path.join(DL, 'test17_logcat.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE %d' % len(out))