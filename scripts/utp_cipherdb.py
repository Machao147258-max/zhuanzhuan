# -*- coding: utf-8 -*-
"""strings+rodata analysis of libcipherdb.so (utp whole-db encryption lib) + zxprotect + ShanYCore"""
import os, sys, io, re, binascii
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
LIB = os.path.join(DL, 'apks', 'utp_decode', 'lib', 'arm64-v8a')

targets = ['libcipherdb.so', 'libzxprotect.so', 'libShanYCore.so']
PAT = re.compile(rb'(aes|cipher|secret|key|iv|salt|encrypt|decrypt|magic|cl_jm|pref|pbkdf|hash|sha|md5|hmac|sign|password|\\x)', re.I)

out = []
for t in targets:
    p = os.path.join(LIB, t)
    if not os.path.exists(p):
        out.append('MISSING %s' % t)
        continue
    data = open(p, 'rb').read()
    strs = re.findall(rb'[\x20-\x7e]{4,}', data)
    hits = [s for s in strs if PAT.search(s)]
    uniq, seen = [], set()
    for s in hits:
        if s in seen: continue
        seen.add(s); uniq.append(s)
    out.append('===== %s (%d B, %d strings, %d hits) =====' % (t, len(data), len(strs), len(uniq)))
    for s in uniq[:100]:
        out.append('  ' + s.decode('latin1')[:160])
    # hex dump first 128 bytes (maybe embedded key table)
    out.append('  -- head hex --')
    out.append('  ' + binascii.hexlify(data[:128]).decode())
    out.append('')

with open(os.path.join(DL, 'test14_cipherdb.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')