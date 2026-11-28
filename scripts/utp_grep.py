# -*- coding: utf-8 -*-
"""utp decode: structure + grep encryption classes & hardcoded keys"""
import os, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
UD = os.path.join(DL, 'apks', 'utp_decode')

out = []
# structure
out.append('=== utp_decode top ===')
if os.path.isdir(UD):
    for e in sorted(os.listdir(UD)):
        p = os.path.join(UD, e)
        if os.path.isdir(p):
            n = sum(len(fs) for _,_,fs in os.walk(p) for f in fs)
            out.append('%-14s %10d items' % (e, n))
        else:
            out.append('%-14s %10d B' % (e, os.path.getsize(p)))
    sm = [x for x in os.listdir(UD) if x.startswith('smali')]
    out.append('smali dirs: %s' % sm)

# grep encryption-related classes in smali (limited scan: filenames first)
out.append('=== utp smali: crypto class files ===')
crypto_hits = []
for root, dirs, files in os.walk(UD):
    rl = root.lower()
    if 'smali' not in rl:
        continue
    for f in files:
        if f.endswith('.smali') and re.search(r'(crypt|cipher|aes|encrypt|decrypt|secret|keychain|securepref)', f, re.I):
            crypto_hits.append(os.path.join(root, f))
out.append('crypto file hits=%d' % len(crypto_hits))
for h in crypto_hits[:60]:
    out.append('  ' + h.replace(UD + os.sep, ''))

# grep SecretKeySpec / AES constants in a few key files
out.append('=== grep SecretKeySpec in utp smali (content) ===')
pat = re.compile(rb'SecretKeySpec|AES/CBC|AES/GCM|AES/ECB|PBEKeySpec|PBKDF2')
found = []
scanned = 0
for root, dirs, files in os.walk(UD):
    if 'smali' not in root.lower():
        continue
    for f in files:
        if not f.endswith('.smali'):
            continue
        p = os.path.join(root, f)
        scanned += 1
        try:
            with open(p, 'rb') as fh:
                d = fh.read(300000)
            if pat.search(d):
                found.append(p)
                if len(found) >= 40:
                    break
        except Exception:
            pass
    if len(found) >= 40:
        break
out.append('scanned=%d found=%d' % (scanned, len(found)))
for h in found[:40]:
    out.append('  ' + h.replace(UD + os.sep, ''))

with open(os.path.join(DL, 'test10_utp.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')