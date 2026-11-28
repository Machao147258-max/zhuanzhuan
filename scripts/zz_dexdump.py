# -*- coding: utf-8 -*-
"""extract classes10.dex, dexdump, grep LoginHelper method signatures"""
import subprocess, sys, io, os, zipfile, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
apk = os.path.join(DL, 'zz_apk0.apk')
DEXDUMP = r'D:\androidsdk\Sdk\build-tools\37.0.0\dexdump.exe'

z = zipfile.ZipFile(apk)
data = z.read('classes10.dex')
dex10 = os.path.join(DL, 'classes10.dex')
open(dex10, 'wb').write(data)
print('wrote classes10.dex', len(data))

r = subprocess.run([DEXDUMP, '-d', dex10], capture_output=True, timeout=600)
txt = r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
dumpfile = os.path.join(DL, 'dex10_dump.txt')
open(dumpfile, 'w', encoding='utf-8').write(txt)
print('dump bytes', len(txt), '->', dumpfile)

# filter LoginHelper region
lines = txt.splitlines()
idx = [i for i, l in enumerate(lines) if 'LoginHelper' in l]
print('LoginHelper lines:', len(idx))
# print class header + first methods
with open(os.path.join(DL, 'test2_loginmethods.txt'), 'w', encoding='utf-8') as f:
    # find Class descriptor for LoginHelper and print following 400 lines
    for i in idx:
        if 'Class descriptor' in lines[i] and 'Lcom/wuba/zhuanzhuan/utils/LoginHelper;' in lines[i]:
            seg = '\n'.join(lines[i:i+400])
            f.write(seg)
            print('wrote segment starting line', i)
            break
    else:
        # fallback: print all loginhelper context lines
        for i in idx:
            f.write('%d: %s\n' % (i, lines[i][:200]))
print('DONE')