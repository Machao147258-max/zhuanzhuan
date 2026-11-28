# -*- coding: utf-8 -*-
"""inspect utp prefs local files: hexdump head/tail, determine which are encrypted vs plain"""
import io, sys, os, glob, binascii
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
dd = os.path.join(DL, 'dynharvest')
out = []
log = out.append

xmls = sorted(glob.glob(os.path.join(dd, '*.xml')))
for f in xmls:
    data = open(f, 'rb').read()
    head = data[:32]
    # plain xml?
    is_plain = b'<' in head or b'xml' in head.lower() or all(32 <= b < 127 for b in head[:64])
    log('%-70s size=%-8d head=%s%s' % (os.path.basename(f), len(data),
        binascii.hexlify(head[:24]).decode(), '' if is_plain else '  <-- CIPHER'))
    if not is_plain and len(data) < 512:
        log('    full-hex: %s' % binascii.hexlify(data).decode()[:600])

with open(os.path.join(DL, 'test22_prefs_heads.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')