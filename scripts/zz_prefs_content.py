# -*- coding: utf-8 -*-
"""inspect utp_prefs xml files: hexdump head, detect cipher vs plain, dump content"""
import io, sys, os, glob, binascii
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
dd = os.path.join(DL, 'dynharvest', 'utp_prefs')
out = []
log = out.append

for f in sorted(os.listdir(dd)):
    p = os.path.join(dd, f)
    data = open(p, 'rb').read()
    head = data[:32]
    plain = b'<' in head and b'xml' in head[:64].lower()
    log('### %s  size=%d  plain=%s' % (f, len(data), plain))
    log('head-hex: %s' % binascii.hexlify(head[:32]).decode())
    if plain:
        log('CONTENT:\n%s' % data.decode('utf-8', 'replace')[:2500])
    else:
        # try b64/hex decode attempts
        log('full-hex(first 256): %s' % binascii.hexlify(data[:256]).decode())
    log('')

with open(os.path.join(DL, 'test23_prefs_content.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')