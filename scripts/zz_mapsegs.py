# -*- coding: utf-8 -*-
"""analyze test25 maps; target libcipherdb/libsqlite/zxprotect segments + heap; dump selected ranges from /proc/pid/mem"""
import subprocess, sys, io, os, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=120):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

maps = open(os.path.join(DL, 'test25_maps.txt'), encoding='utf-8', errors='replace').read()
# find pid line
psline = [l for l in maps.splitlines() if 'ps ===' in l or 'pid:' in l]
log('ps section: ' + ' | '.join(psline))

# find libcipherdb / libsqlite / zxprotect / heap segments
interesting = {}
for line in maps.splitlines():
    m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s+(.*)$', line)
    if not m: continue
    start, end, perm, path = m.group(1), m.group(2), m.group(3), m.group(4)
    if any(k in path for k in ['cipherdb', 'libsqlite', 'zxprotect', 'DexHelper', 'conceal', 'encryptlog', '[heap]']):
        interesting.setdefault(path, []).append((start, end, perm))

for path, segs in sorted(interesting.items()):
    log('== %s' % path)
    for s in segs:
        log('   %s-%s %s' % s)

with open(os.path.join(DL, 'test27_mapsegs.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')