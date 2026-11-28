# -*- coding: utf-8 -*-
"""strings scan on key .so files: hunt keys/secrets/algos"""
import os, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
LIB = os.path.join(DL, 'apks', 'zz_decode', 'lib', 'arm64-v8a')

targets = ['libdu.so', 'libapp.so', 'libkyctoolkit.so', 'libcrypto.so', 'libdownloadproxy.so']
KEYS = re.compile(rb'(AES|aes|SecretKey|DES|3DES|RSA|CBC|ECB|GCM|iv|key|secret|token|sign|md5|sha|encrypt|decrypt|cl_jm|ZLog|dobby|Vector_|x?or|base64|salt)[A-Za-z0-9_\-\.]{0,40}', re.I)

out = []
for t in targets:
    p = os.path.join(LIB, t)
    if not os.path.exists(p):
        out.append('MISSING %s' % t)
        continue
    data = open(p, 'rb').read()
    # extract ascii strings len>=6
    strs = re.findall(rb'[\x20-\x7e]{6,}', data)
    out.append('=== %s (%d B, %d strings) ===' % (t, len(data), len(strs)))
    hits = []
    for s in strs:
        if KEYS.search(s):
            hits.append(s)
    seen = set()
    for h in hits:
        hh = h[:120]
        if hh in seen:
            continue
        seen.add(hh)
        out.append('  ' + hh.decode('latin1'))
    out.append('  [%d key-ish strings]' % len(seen))

with open(os.path.join(DL, 'test7_so_strings.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')