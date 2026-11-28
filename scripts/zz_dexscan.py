# -*- coding: utf-8 -*-
"""open apk as zip, decompress classes*.dex, scan for LoginActivity + launch factory strings"""
import sys, io, os, zipfile, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
apk = os.path.join(DL, 'zz_apk0.apk')

out = []
log = out.append

z = zipfile.ZipFile(apk)
names = z.namelist()
log('entries: %d' % len(names))
dexes = [n for n in names if n.startswith('classes') and n.endswith('.dex')]
log('dex files: %s' % dexes)

def scan_dex(data, label):
    hits = []
    end = min(len(data), 300_000_000)
    block = data[:end]
    start = 0
    while True:
        i = block.find(b'LoginActivity', start)
        if i < 0:
            break
        lo = max(0, i - 60); hi = min(len(block), i + 80)
        raw = block[lo:hi]
        s = ''.join(chr(b) if 32 <= b < 127 else ' ' for b in raw)
        hits.append((i, s))
        start = i + 1
    return hits

for dn in dexes:
    data = z.read(dn)
    hits = scan_dex(data, dn)
    log('=== %s size=%d LoginActivity hits=%d ===' % (dn, len(data), len(hits)))
    for i, s in hits[:100]:
        log('%10d | %s' % (i, s))
    if hits:
        break  # once found, stop extra noise

with open(os.path.join(DL, 'test2_logindex.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')