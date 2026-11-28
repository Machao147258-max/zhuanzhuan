# -*- coding: utf-8 -*-
"""run dexdump -d on classes6.dex via subprocess, write to file, then scan"""
import subprocess, sys, io, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
dexdump = r'D:\androidsdk\Sdk\build-tools\36.0.0\dexdump.exe'
out = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\classes6_dis.txt'
dex = r'F:\apk逆向,测试\转转\dex\classes6.dex'
print('dexdump exists:', os.path.exists(dexdump), 'dex exists:', os.path.exists(dex))
with open(out, 'wb') as f:
    p = subprocess.run([dexdump, '-d', dex], stdout=f, stderr=subprocess.PIPE)
print('rc:', p.returncode)
print('stderr:', p.stderr[:2000].decode('utf-8', 'replace'))
print('out size:', os.path.getsize(out))