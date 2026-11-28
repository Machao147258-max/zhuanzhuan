# -*- coding: utf-8 -*-
"""objdump/readelf: locate dKeySf$m / Ivq3L / IvNEd in libzxprotect.so, dump surrounding rodata"""
import subprocess, sys, io, os, re, binascii
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
SO = os.path.join(DL, 'apks', 'utp_decode', 'lib', 'arm64-v8a', 'libzxprotect.so')

out = []
log = out.append

log('=== magic ===')
log(open(SO, 'rb').read(16).hex())

data = open(SO, 'rb').read()
for name in [b'dKeySf$m', b'Ivq3L', b'IvNEd']:
    offs = [m.start() for m in re.finditer(re.escape(name), data)]
    log('%r at %s' % (name, offs))
    for o in offs:
        ctx = data[max(0, o-48):o+128]
        log('  ctx: %r' % ctx)
        log('  hex: %s' % binascii.hexlify(ctx).decode())

log('=== readelf sections ===')
r = subprocess.run(['readelf', '-S', SO], capture_output=True, timeout=60)
log(r.stdout.decode('utf-8', 'replace')[:2500])
r2 = subprocess.run(['readelf', '-s', SO], capture_output=True, timeout=60)
log('=== symbols (zx/key/iv) ===')
for line in r2.stdout.decode('utf-8', 'replace').splitlines():
    if re.search(r'(z0_|dKeySf|Ivq|key|iv|_a$|Encrypt|Decrypt)', line, re.I):
        log('  ' + line[:170])

with open(os.path.join(DL, 'test15_zxprotect.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')