# -*- coding: utf-8 -*-
"""pull device config.json (real) and inspect zhuanzhuan hooks"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

r = subprocess.run([ADB, '-s', D, 'pull', '/data/local/tmp/lsp_universal/config.json', os.path.join(DL, 'device_config.json')], capture_output=True, timeout=60)
print(r.stdout.decode('utf-8','replace'))
print(r.stderr.decode('utf-8','replace'))

data = open(os.path.join(DL, 'device_config.json'), 'rb').read()
print('SIZE', len(data), 'HEAD', data[:8])
# determine encoding
txt = None
for enc in ('utf-8', 'utf-16-le', 'utf-16'):
    try:
        txt = data.decode(enc)
        print('DECODED AS', enc)
        break
    except Exception as e:
        print(enc, 'fail', e)
if txt:
    print('----- JSON first 3000 ch -----')
    print(txt[:3000])