# -*- coding: utf-8 -*-
"""deep strings on security so: conceal, encryptlog, signLib, CtaApiLib, turingmfa, zz-logic"""
import os, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
LIB = os.path.join(DL, 'apks', 'zz_decode', 'lib', 'arm64-v8a')

targets = ['libconceal.so', 'libencryptlog.so', 'libsignLib.so', 'libCtaApiLib.so', 'libzz-logic.so', 'libturingmfa.so', 'libdexvmp.so']
PAT = re.compile(rb'(aes|cipher|secret|key|iv|salt|sha|md5|hmac|encrypt|decrypt|xor|conceal|zlog|cl_jm|sign|token|http|api|\.a5b|gdapi|buffer|keychain|pref)', re.I)

out = []
for t in targets:
    p = os.path.join(LIB, t)
    if not os.path.exists(p):
        out.append('MISSING %s' % t)
        continue
    data = open(p, 'rb').read()
    strs = re.findall(rb'[\x20-\x7e]{5,}', data)
    # rodata-ish long strings first, then key-ish
    hits = [s for s in strs if PAT.search(s)]
    uniq = []
    seen = set()
    for s in hits:
        if s in seen: continue
        seen.add(s)
        uniq.append(s)
    out.append('=== %s (%d B, %d strs, %d hits) ===' % (t, len(data), len(strs), len(uniq)))
    for s in uniq[:60]:
        out.append('  ' + s.decode('latin1')[:140])
    out.append('')

with open(os.path.join(DL, 'test9_so_sec.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')