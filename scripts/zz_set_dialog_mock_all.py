# -*- coding: utf-8 -*-
"""set zhuanzhuan Dialog#show action log->mock (same as zhitong)"""
import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
P = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_utf8.json'

with open(P, 'r', encoding='utf-8') as f:
    cfg = json.load(f)

targets = cfg['targets']
changed = {}
for pkg in ('com.wuba.zhuanzhuan', 'net.unitepower.zhitong'):
    if pkg not in targets:
        continue
    for h in targets[pkg]['hooks']:
        if h.get('type') == 'generic' and h.get('className') == 'android.app.Dialog' and h.get('methodName') == 'show':
            if h.get('action') != 'mock':
                h['action'] = 'mock'
                h['mockReturnValue'] = 'null'
                h['mockReturnType'] = 'null'
                changed[pkg] = True
with open(P, 'w', encoding='utf-8') as f:
    json.dump(cfg, f, ensure_ascii=False, indent=2)
print('changed:', changed)
for pkg in ('com.wuba.zhuanzhuan', 'net.unitepower.zhitong'):
    print('==', pkg)
    for h in targets[pkg]['hooks']:
        print(' ', h.get('type'), h.get('className',''), h.get('methodName',''), h.get('action',''), h.get('mockReturnValue',''))