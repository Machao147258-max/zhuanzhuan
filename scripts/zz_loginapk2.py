# -*- coding: utf-8 -*-
"""python-based strings scan on apk bytes for LoginActivity refs (dex string pool is plaintext utf8)"""
import sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
apk = os.path.join(DL, 'zz_base.apk')

out = []
log = out.append

data = open(apk, 'rb').read()
log('size %d' % len(data))

# scan for utf8 strings around LoginActivity (grab 80 bytes context)
idx = 0
hits = []
pat = re.compile(rb'[ -~]{8,}')
# find all occurrences of 'LoginActivity' substring
start = 0
while True:
    i = data.find(b'LoginActivity', start)
    if i < 0:
        break
    # extract readable string containing it (expand window)
    lo = max(0, i - 40)
    hi = min(len(data), i + 60)
    ctx = data[lo:hi]
    # strip to printable
    s = ''.join(chr(b) if 32 <= b < 127 else ' ' for b in ctx).strip()
    hits.append((i, s))
    start = i + 1

log('LoginActivity occurrences: %d' % len(hits))
for i, s in hits[:120]:
    log('%10d | %s' % (i, s))

with open(os.path.join(DL, 'test2_loginapk2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')