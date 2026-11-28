# -*- coding: utf-8 -*-
"""analyze dumped so segments: strings for keys, sqlite hooks, open/read interposition, cipher names"""
import io, sys, os, re, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
SD = os.path.join(DL, 'so_dumps')

out = []
log = out.append

PATTERNS = [
    rb'(?i)(pass|password|passwd|key|secret|cipher|decrypt|encrypt|iv\b|salt|seed|aes|des|rc4|blowfish|sqlite3_key|PRAGMA key)',
    rb'[0-9a-fA-F]{16,64}',
    rb'[\x20-\x7e]{8,}',
]

for f in sorted(os.listdir(SD)):
    p = os.path.join(SD, f)
    data = open(p, 'rb').read()
    log('===== %s (%d bytes) =====' % (f, len(data)))
    # printable strings
    strs = re.findall(rb'[\x20-\x7e]{6,}', data)
    keys = []
    for s in strs:
        if re.search(rb'(?i)(key|pass|cipher|enc|dec|aes|sqlite|open|read|write|hook|dex|vmp|zx|cl_jm|conceal|IV|salt)', s):
            keys.append(s.decode('ascii', 'replace'))
    seen = set()
    for k in keys:
        if k in seen: continue
        seen.add(k)
    for k in keys[:80]:
        log('  STR: %s' % k)
    # hex blobs
    log('  -- hex-ish strings --')
    hexs = re.findall(rb'\b[0-9a-fA-F]{24,64}\b', data)
    for h in sorted(set(hexs))[:30]:
        log('  HEX: %s' % h.decode())

open(os.path.join(DL, 'test35_sodump_strings.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('WROTE')