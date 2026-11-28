# -*- coding: utf-8 -*-
"""get current utp pid + maps; dump rw segments of libcipherdb/libsqlite/zxprotect + heap; grep for sqlite3_key/PRAGMA/password strings"""
import subprocess, sys, io, os, re, time, binascii, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=120):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

ps = adb('ps -A | grep zhitong')
log('=== ps ===\n%s' % ps)
pids = [l.split()[1] for l in ps.splitlines() if 'zhitong' in l and ':' not in l.split()[8]] if len(ps.splitlines())>0 else []
# main process = no colon suffix
mainpid = None
for l in ps.splitlines():
    parts = l.split()
    if len(parts) >= 9 and 'zhitong' in parts[8] and ':' not in parts[8]:
        mainpid = parts[1]
        break
if not mainpid and pids:
    mainpid = pids[0]
log('main pid: %s' % mainpid)

if mainpid:
    maps = adb('cat /proc/%s/maps 2>&1' % mainpid, t=30)
    open(os.path.join(DL, 'maps_%s.txt' % mainpid), 'w', encoding='utf-8', errors='replace').write(maps)
    log('maps lines: %d' % len(maps.splitlines()))
    # interesting segments
    segs = []
    for line in maps.splitlines():
        m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s+(.*)$', line)
        if not m: continue
        start, end, perm, path = int(m.group(1),16), int(m.group(2),16), m.group(3), m.group(4)
        if any(k in path for k in ['cipherdb','libsqlite','zxprotect','DexHelper','conceal','encryptlog','libapp','bootstrap']):
            segs.append((start,end,perm,path))
            log('SEG %012x-%012x %s %s' % (start, end, perm, path))
    # heap
    for line in maps.splitlines():
        if '[heap]' in line:
            m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)', line)
            if m:
                segs.append((int(m.group(1),16), int(m.group(2),16), 'rw', '[heap]'))
                log('SEG %s %s' % (m.group(1), m.group(2)))
    json.dump({'pid': mainpid, 'segs': [[hex(s),hex(e),p,pa] for s,e,p,pa in segs]}, open(os.path.join(DL,'segs_%s.json'%mainpid),'w'))
    log('segs saved: %d' % len(segs))

with open(os.path.join(DL, 'test27b_segs.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')