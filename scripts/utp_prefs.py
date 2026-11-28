# -*- coding: utf-8 -*-
"""pull all utp prefs locally + inspect encryption format; utp lib so inventory"""
import os, sys, io, subprocess, binascii
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PD = os.path.join(DL, 'dynharvest', 'utp_prefs')
os.makedirs(PD, exist_ok=True)

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

prefs = adb('ls /data/data/net.unitepower.zhitong/shared_prefs/ 2>/dev/null').split()
log('count=%d' % len(prefs))
for f in prefs:
    src = '/data/data/net.unitepower.zhitong/shared_prefs/%s' % f
    dst = os.path.join(PD, f)
    subprocess.run([ADB, '-s', D, 'pull', src, dst], capture_output=True, timeout=120)
    if os.path.exists(dst):
        d = open(dst, 'rb').read()
        h = d[:24]
        plain = d.startswith(b'<?xml') or d.startswith(b'<map') or b'<string' in d[:200]
        log('%-52s %5dB  %s  %s' % (f, len(d), 'PLAIN' if plain else 'CIPHER', binascii.hexlify(h[:16]).decode()))

log('')
log('=== utp lib so inventory (arm64) ===')
lib = os.path.join(DL, 'apks', 'utp_decode', 'lib', 'arm64-v8a')
if os.path.isdir(lib):
    sos = sorted([(os.path.getsize(os.path.join(lib, f)), f) for f in os.listdir(lib) if f.endswith('.so')], reverse=True)
    for sz, f in sos:
        log('%10d  %s' % (sz, f))

with open(os.path.join(DL, 'test13_utpprefs.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')