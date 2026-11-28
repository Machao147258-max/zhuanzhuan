# -*- coding: utf-8 -*-
"""extract login package class descriptors + LoginActivity method context from classes10.dex"""
import sys, io, os, zipfile, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
apk = os.path.join(DL, 'zz_apk0.apk')

out = []
log = out.append

z = zipfile.ZipFile(apk)
data = z.read('classes10.dex')

# 1) all readable strings mentioning com/zhuanzhuan/login
start = 0
loginrefs = []
while True:
    i = data.find(b'com/zhuanzhuan/login', start)
    if i < 0:
        break
    lo = max(0, i - 20); hi = min(len(data), i + 90)
    raw = data[lo:hi]
    s = ''.join(chr(b) if 32 <= b < 127 else ' ' for b in raw)
    # trim to descriptor boundaries
    loginrefs.append(s.strip())
    start = i + 1
log('com/zhuanzhuan/login refs: %d' % len(loginrefs))
for s in loginrefs[:120]:
    log(' | %s' % s)

# 2) method names near LoginActivity (jump helpers)
log('=== jump/login method name pool ===')
for kw in [b'jumpToLogin', b'startLogin', b'gotoLogin', b'actionLogin', b'LoginHelper', b'LoginManager', b'loginAction', b'loginHelper', b'LoginEntry', b'hasLogin', b'isLogin']:
    i = data.find(kw)
    if i >= 0:
        lo = max(0, i - 40); hi = min(len(data), i + 80)
        s = ''.join(chr(b) if 32 <= b < 127 else ' ' for b in data[lo:hi]).strip()
        log('HIT %s :: %s' % (kw.decode(), s))
    else:
        log('miss %s' % kw.decode())

with open(os.path.join(DL, 'test2_loginpkg.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')