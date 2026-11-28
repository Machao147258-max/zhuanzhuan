# -*- coding: utf-8 -*-
"""re-scan ALL rw anon/heap segs >=256KB for 'SQLite format 3' and '9de2da3d' (encrypted header present?)"""
import subprocess, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PID = '4860'

def adb(cmd, t=600):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

maps = open(os.path.join(DL, 'maps_4860.txt'), encoding='utf-8', errors='replace').read()
segs = []
for line in maps.splitlines():
    m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s*(.*)$', line)
    if not m: continue
    start = int(m.group(1), 16); end = int(m.group(2), 16); perm = m.group(3); path = m.group(4)
    if 'rw' not in perm: continue
    if path.strip() not in ('', '[heap]'): continue
    sz = end - start
    if sz >= 262144:
        segs.append((start, end, sz))

log('rw anon segs >=256KB: %d' % len(segs))
hits = 0
for s, e, sz in sorted(segs, key=lambda x: -x[2]):
    dev = '/data/local/tmp/x.bin'
    sc = ('dd if=/proc/%s/mem bs=4096 skip=%d count=%d of=%s 2>/dev/null; '
          'grep -a -l "SQLite format 3" %s; '
          'grep -a -c "SQLite format 3" %s') % (PID, s//4096, sz//4096+1, dev, dev, dev)
    r = adb(sc, t=240)
    lines = r.strip().splitlines()
    if any(l.strip().isdigit() for l in lines):
        cnt = [int(l.strip()) for l in lines if l.strip().isdigit()]
        if cnt and cnt[0] > 0:
            log('  HIT %012x-%012x (%dKB): count=%d' % (s, e, sz//1024, cnt[0]))
            hits += 1
    adb('rm -f %s' % dev)
log('total segments with sqlite magic: %d' % hits)

open(os.path.join(DL, 'test36_allsql.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('WROTE')