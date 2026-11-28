# -*- coding: utf-8 -*-
"""full so list + identify security libs + utp decode progress"""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
LIB = os.path.join(DL, 'apks', 'zz_decode', 'lib', 'arm64-v8a')

out = []
out.append('=== all arm64-v8a so ===')
if os.path.isdir(LIB):
    for sz, f in sorted([(os.path.getsize(os.path.join(LIB, f)), f) for f in os.listdir(LIB) if f.endswith('.so')], reverse=True):
        out.append('%10d  %s' % (sz, f))

out.append('')
out.append('=== utp decode progress ===')
lg = os.path.join(DL, 'apks', 'utp_apktool.log')
if os.path.exists(lg):
    out.append(open(lg, encoding='utf-8', errors='replace').read()[-900:])
r = sub = None
import subprocess
r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq java.exe'], capture_output=True, timeout=30)
out.append(r.stdout.decode('gbk', 'replace')[:400])
ud = os.path.join(DL, 'apks', 'utp_decode')
if os.path.isdir(ud):
    out.append('utp_decode entries: %d' % len(os.listdir(ud)))
    out.append(', '.join(sorted(os.listdir(ud))[:30]))

with open(os.path.join(DL, 'test8_solist.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')