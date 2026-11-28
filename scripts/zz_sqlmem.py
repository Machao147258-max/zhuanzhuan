# -*- coding: utf-8 -*-
"""device-side scan of anon/heap segs for 'SQLite format 3' and PRAGMA key strings; report hit offsets"""
import subprocess, sys, io, os, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PID = '3724'

def adb(cmd, t=300):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

segs = [
    (0x400068000000, 0x4000691de000),
    (0x4000691de000, 0x40006a013000),
    (0x7b9f1f0ca000, 0x7b9f1f6ca000),
    (0x7b9f24600000, 0x7b9f24ad4000),
    (0x7b9f1a800000, 0x7b9f1ac00000),
    (0x7b9f21200000, 0x7b9f21600000),
    (0x7b9f255f7000, 0x7b9f25800000),
    (0x7b9f1e6fa000, 0x7b9f1e8fa000),
    (0x7b9f1ea00000, 0x7b9f1ec00000),
    (0x7b9f20e00000, 0x7b9f21000000),
    (0x7b9f24bff000, 0x7b9f24dfe000),
    (0x4000210e8000, 0x400021210000),
    (0x7b9f1d4b8000, 0x7b9f1d5b8000),
    (0x7b9f1e3f3000, 0x7b9f1e4f3000),
    (0x7b9f1edc3000, 0x7b9f1eec3000),
    (0x7b9f20bfe000, 0x7b9f20cfe000),
    (0x7b9f75580000, 0x7b9f75680000),
    (0x7b9f98124000, 0x7b9f98224000),
]

for idx, (s, e) in enumerate(segs):
    sz = e - s
    dev = '/data/local/tmp/seg%d.bin' % idx
    # dd then grep inside device
    cmd = 'dd if=/proc/%s/mem bs=4096 skip=%d count=%d of=%s 2>/dev/null; grep -a -b -o -E "SQLite format 3|PRAGMA key|sqlite3_key|SQLCipher cipher" %s | head -20' % (
        PID, s//4096, sz//4096+1, dev, dev)
    r = adb(cmd, t=240)
    hits = [l for l in r.splitlines() if 'SQLite' in l or 'PRAGMA' in l or 'sqlite3' in l]
    log('=== seg%d %012x-%012x (%d MB) ===' % (idx, s, e, sz//1048576))
    if hits:
        for h in hits[:20]:
            log('  HIT: %s' % h)
    else:
        log('  (no sqlite magic)')
    adb('rm -f %s' % dev)

with open(os.path.join(DL, 'test30_sqlmem.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')