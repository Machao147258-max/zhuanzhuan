# -*- coding: utf-8 -*-
"""analyze zhitong.apk: dex list, login classes, risk strings"""
import zipfile, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
apk = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zhitong.apk'
z = zipfile.ZipFile(apk)
names = z.namelist()
dexs = [n for n in names if re.match(r'classes\d*\.dex$', n)]
so64 = [n for n in names if n.startswith('lib/arm64-v8a/')]
so32 = [n for n in names if n.startswith('lib/armeabi-v7a/')]
print('total entries:', len(names))
print('dex:', dexs)
print('so64:', len(so64), 'so32:', len(so32))
print('sample so64:', [n.split('/')[-1] for n in so64[:40]])
# native libs with "sec|risk|safe|guard|sign" in name
for n in so64:
    base = n.split('/')[-1].lower()
    if any(k in base for k in ['sec', 'risk', 'safe', 'guard', 'sign', 'tcl', 'noc', 'protect', 'shell', 'sgn', 'msao']):
        print('  SECLIB:', n)