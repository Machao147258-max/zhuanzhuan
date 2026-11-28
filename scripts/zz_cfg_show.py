# -*- coding: utf-8 -*-
"""inspect current cfg json hook entries for format; check GenericHook mockReturnType support"""
import sys, io, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
j = json.load(open(WS + r'\zz_cfg_utf8.json', encoding='utf-8'))
print('keys:', list(j.keys()))
for pkg, t in j.get('targets', {}).items():
    print('== target', pkg, 'enabled=', t.get('enabled'))
    for h in t.get('hooks', []):
        print(json.dumps(h, ensure_ascii=False)[:300])