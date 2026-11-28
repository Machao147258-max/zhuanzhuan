# -*- coding: utf-8 -*-
"""replace zhitong Dialog#show action log->mock via marker 'net.unitepower.zhitong' block"""
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
P = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_utf8.json'

with open(P, 'r', encoding='utf-8') as f:
    cfg = json.load(f)

zh = cfg['targets']['net.unitepower.zhitong']
found = False
for h in zh['hooks']:
    if h.get('type') == 'generic' and h.get('className') == 'android.app.Dialog' and h.get('methodName') == 'show':
        if h.get('action') == 'log':
            h['action'] = 'mock'
            h['mockReturnValue'] = 'null'
            h['mockReturnType'] = 'null'
            found = True
with open(P, 'w', encoding='utf-8') as f:
    json.dump(cfg, f, ensure_ascii=False, indent=2)
print('dialog mock set:', found)
# verify
with open(P, 'r', encoding='utf-8') as f:
    cfg = json.load(f)
for h in cfg['targets']['net.unitepower.zhitong']['hooks']:
    print(h.get('type'), h.get('className',''), h.get('methodName',''), h.get('action',''), h.get('mockReturnValue',''))