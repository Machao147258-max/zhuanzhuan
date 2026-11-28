# -*- coding: utf-8 -*-
"""list rw anon/heap segments from maps_3724.txt, prioritize >1MB for SQLite format 3 scan"""
import io, sys, os, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
maps = open(os.path.join(DL, 'maps_3724.txt'), encoding='utf-8', errors='replace').read()

big = []
total_anon = 0
for line in maps.splitlines():
    m = re.match(r'^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s*(.*)$', line)
    if not m: continue
    start = int(m.group(1), 16); end = int(m.group(2), 16); perm = m.group(3); path = m.group(4)
    if 'rw' not in perm: continue
    if path.strip() not in ('', '[heap]'):
        continue
    sz = end - start
    total_anon += sz
    if sz >= 262144:  # >=256KB
        big.append((start, end, sz, path.strip() or 'anon'))
    if path.strip() == '[heap]':
        big.append((start, end, sz, '[heap]'))

print('total rw anon+heap bytes: %d MB' % (total_anon//1048576))
print('segments >=256KB:')
for s, e, sz, p in sorted(big, key=lambda x: -x[2]):
    print('  %012x-%012x %7d KB %s' % (s, e, sz//1024, p))
print('count:', len(big))