# -*- coding: utf-8 -*-
"""inspect raw bytes of cfg file"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_dev.json'
raw = open(p, 'rb').read()
print('file size:', len(raw))
print('head bytes:', raw[:80].hex())
# try decodings
for enc in ['utf-16-le', 'utf-16', 'utf-8-sig', 'utf-8']:
    try:
        t = raw.decode(enc)
        print('--- decode via', enc, '---')
        print(t[:500])
        print('...')
        break
    except Exception as e:
        print(enc, 'fail:', e)