# -*- coding: utf-8 -*-
"""dump runtime libzxprotect.so + libcipherdb.so + libsqlite.so loaded segments (r-x/rw) from pid 4860 mem, pull, extract strings"""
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
targets = {}
for line in maps.splitlines():
    m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)', line)
    if not m: continue
    start, end, perm = int(m.group(1),16), int(m.group(2),16), m.group(3)
    path = line[m.end():].strip() if m.end() < len(line) else ''
    base = path.split('/')[-1]
    for name in ['libzxprotect.so', 'libcipherdb.so', 'libsqlite.so', 'libDexHelper-x86.so', 'libconceal.so']:
        if name in path and ('r' in perm):
            targets.setdefault(name, []).append((start, end, perm, path))
            log('SEG %s %012x-%012x %s %s' % (name, start, end, perm, path))

os.makedirs(os.path.join(DL, 'so_dumps'), exist_ok=True)
for name, segs in targets.items():
    for i, (s, e, perm, path) in enumerate(segs):
        dev = '/data/local/tmp/d_%s_%d.bin' % (name.replace('.so',''), i)
        sz = e - s
        if sz > 64*1048576:  # skip huge
            log('skip %s seg %d (too big %dMB)' % (name, i, sz//1048576))
            continue
        cmd = 'dd if=/proc/%s/mem bs=4096 skip=%d count=%d of=%s 2>/dev/null; ls -la %s' % (PID, s//4096, sz//4096+1, dev, dev)
        r = adb(cmd, t=240)
        log('dump %s seg%d %012x-%012x %s -> %s' % (name, i, s, e, perm, r.strip().splitlines()[-1] if r.strip() else ''))
        pull = subprocess.run([ADB, '-s', D, 'pull', dev, os.path.join(DL, 'so_dumps', '%s_%d.bin' % (name.replace('.so',''), i))], capture_output=True, timeout=180)
        log('  pull rc=%d' % pull.returncode)
        adb('rm -f %s' % dev)

open(os.path.join(DL, 'test34_sodumps.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('WROTE')