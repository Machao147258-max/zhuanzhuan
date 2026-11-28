# -*- coding: utf-8 -*-
"""dump full decoded config.json"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_dev.json'
raw = open(p, 'rb').read()
t = raw.decode('utf-16-le')
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_dev_utf8.json', 'w', encoding='utf-8').write(t.replace('\ufeff', ''))
print(t)