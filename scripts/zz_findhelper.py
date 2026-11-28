# -*- coding: utf-8 -*-
"""locate LoginHelper class dex + find jumpToLogin* method signatures via dex method_id parse (approximation)"""
import sys, io, os, zipfile, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
apk = os.path.join(DL, 'zz_apk0.apk')

out = []
log = out.append

# find which dex contains the class descriptor
z = zipfile.ZipFile(apk)
target_class = b'Lcom/wuba/zhuanzhuan/utils/LoginHelper;'
for n in z.namelist():
    if not n.endswith('.dex'):
        continue
    data = z.read(n)
    if target_class in data:
        log('FOUND LoginHelper clazz in %s (size %d)' % (n, len(data)))
        # check jump methods in same dex
        for m in [b'jumpToLogin', b'jumpToLoginActivity', b'jumpToLoginFinal']:
            hits = [x.start() for x in re.finditer(re.escape(m), data)]
            log('  method-name %s occurrences: %d' % (m.decode(), len(hits)))
        # look for context around LoginHelper descriptor (class uses)
        i = data.find(target_class)
        lo = max(0, i-60); hi = min(len(data), i+200)
        s = ''.join(chr(b) if 32 <= b < 127 else ' ' for b in data[lo:hi])
        log('  context: %s' % s)

# also check tools availability
log('=== tools ===')
for t in ['jadx', 'jadx.bat', 'apktool', 'apktool.bat', 'baksmali', 'dexdump.exe']:
    import shutil
    p = shutil.which(t)
    log('  %s -> %s' % (t, p))
# check common install dirs
for d in [r'D:\tools', r'C:\tools', r'D:\androidsdk\Sdk\build-tools']:
    if os.path.isdir(d):
        try:
            for f in os.listdir(d)[:20]:
                log('  dir %s: %s' % (d, f))
        except Exception:
            pass

with open(os.path.join(DL, 'test2_loghelper.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')