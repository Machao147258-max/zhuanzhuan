# -*- coding: utf-8 -*-
"""device-side scan big anon/heap segs for 'SQLite format 3' & PRAGMA/sqlcipher strings"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PID = '3724'

def adb(cmd, t=600):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

segs = [
    (0x400068000000, 0x4000691de000, 's0_heap18m'),
    (0x4000691de000, 0x40006a013000, 's1_heap14m'),
    (0x7b9f1f0ca000, 0x7b9f1f6ca000, 's2_6m'),
    (0x7b9f24600000, 0x7b9f24ad4000, 's3_5m'),
    (0x7b9f1a800000, 0x7b9f1ac00000, 's4_4m'),
    (0x7b9f21200000, 0x7b9f21600000, 's5_4m'),
    (0x7b9f255f7000, 0x7b9f25800000, 's6_2m'),
    (0x7b9f1e6fa000, 0x7b9f1e8fa000, 's7_2m'),
    (0x7b9f1ea00000, 0x7b9f1ec00000, 's8_2m'),
    (0x7b9f20e00000, 0x7b9f21000000, 's9_2m'),
    (0x7b9f24bff000, 0x7b9f24dfe000, 's10_2m'),
    (0x4000210e8000, 0x400021210000, 's11_1m'),
]

out = []
log = out.append
for s, e, name in segs:
    dev = '/data/local/tmp/%s.bin' % name
    sz = e - s
    cmd = ('dd if=/proc/%s/mem bs=65536 skip=%d count=%d of=%s 2>/dev/null; '
           'grep -a -c "SQLite format 3" %s; '
           'grep -a -o -E "SQLite format 3|PRAGMA key|sqlcipher|sqlite3_key|SQLCIPHER" %s | head -5') % (
        PID, s//65536, sz//65536+1, dev, dev, dev)
    r = adb(cmd, t=300)
    log('=== %s (%d MB) ===' % (name, sz//1048576))
    log(r[:800])
    adb('rm -f %s' % dev)

open(os.path.join(DL, 'test32_sqlmem2.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('WROTE')