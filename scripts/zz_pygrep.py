# -*- coding: utf-8 -*-
"""Python recursive content search over smali (no rg dependency)"""
import os, sys, io, re, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
ZD = os.path.join(DL, 'apks', 'zz_decode')

patterns = [
    (r'gdapi\.a5b\.cc', 'gdapi domain'),
    (r'cl_jm_c9|cl_jm_b1|cl_jm_c3|cl_jm_c4', 'cl_jm keys'),
    (r'ZLogKeyChain|getCipherKey|getMacKey', 'ZLogKeyChain'),
    (r'SecretKeySpec', 'SecretKeySpec'),
]

out = []
t0 = time.time()
for pat, label in patterns:
    rx = re.compile(pat)
    hits = []
    scanned = 0
    for root, dirs, files in os.walk(ZD):
        # only walk smali dirs + assets to save time
        rl = root.lower()
        if 'smali' not in rl and 'assets' not in rl and 'lib' not in rl:
            continue
        for f in files:
            if not f.endswith(('.smali', '.xml', '.json', '.txt', '.js', '.vo')):
                continue
            p = os.path.join(root, f)
            scanned += 1
            try:
                with open(p, 'rb') as fh:
                    data = fh.read(200000)
                if rx.search(data):
                    hits.append(p)
                    if len(hits) >= 25:
                        break
            except Exception:
                pass
        if len(hits) >= 25:
            break
    rel = [h.replace(ZD + os.sep, '') for h in hits]
    out.append('=== %s ===  (%d hits, scanned %d, %.1fs)' % (label, len(rel), scanned, time.time()-t0))
    for h in rel[:20]:
        out.append('  ' + h)

# lib so list
lib = os.path.join(ZD, 'lib')
out.append('=== lib inventory ===')
if os.path.isdir(lib):
    for arch in sorted(os.listdir(lib)):
        ap = os.path.join(lib, arch)
        if os.path.isdir(ap):
            sos = [(os.path.getsize(os.path.join(ap, f)), f) for f in os.listdir(ap) if f.endswith('.so')]
            out.append('%-12s %d so' % (arch, len(sos)))
            for sz, f in sorted(sos, reverse=True)[:25]:
                out.append('    %10d  %s' % (sz, f))

with open(os.path.join(DL, 'test6_static.txt'), 'w', encoding='utf-8') as fo:
    fo.write('\n'.join(out))
print('WROTE', len(out))