# -*- coding: utf-8 -*-
"""1) re-scan mem for 'SQLite format 3' now that business dbs are open (pid 4860)
2) check /proc/4860/fd for db files, try reading decrypted content"""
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

log('=== fd of db files ===')
fd = adb(r'ls -la /proc/%s/fd 2>&1 | grep -a -E "databases|\.db" | head -40' % PID, t=60)
log(fd)

log('=== try read fd content for a db ===')
cmd = ('for fd in $(ls /proc/%s/fd | head -300); do '
       't=$(readlink /proc/%s/fd/$fd 2>/dev/null); '
       'echo "$t" | grep -q databases || continue; '
       'echo "--fd $fd -> $t"; '
       'dd if=/proc/%s/fd/$fd bs=64 count=1 2>/dev/null | xxd | head -2; '
       'done 2>&1 | head -80') % (PID, PID, PID)
log(adb(cmd, t=180))

log('=== mem rescan sqlite magic ===')
maps = adb('cat /proc/%s/maps' % PID, t=30)
open(os.path.join(DL, 'maps_4860.txt'), 'w').write(maps)
segs = []
for line in maps.splitlines():
    m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s*(.*)$', line)
    if not m: continue
    start = int(m.group(1), 16); end = int(m.group(2), 16); perm = m.group(3); path = m.group(4)
    if 'rw' not in perm: continue
    if path.strip() not in ('', '[heap]'): continue
    sz = end - start
    if sz >= 1048576:
        segs.append((start, end, sz))
log('big anon segs: %d' % len(segs))
for s, e, sz in sorted(segs, key=lambda x: -x[2])[:25]:
    dev = '/data/local/tmp/m.bin'
    sc = ('dd if=/proc/%s/mem bs=65536 skip=%d count=%d of=%s 2>/dev/null; '
          'grep -a -c "SQLite format 3" %s') % (PID, s//65536, sz//65536+1, dev, dev)
    r = adb(sc, t=300)
    cnt = r.strip()
    if cnt.isdigit() and int(cnt) > 0:
        log('  HIT %012x-%012x (%dMB): count=%s' % (s, e, sz//1048576, cnt))
    adb('rm -f %s' % dev)

open(os.path.join(DL, 'test33_fdsql.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('WROTE')