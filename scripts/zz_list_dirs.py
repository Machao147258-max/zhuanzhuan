# -*- coding: utf-8 -*-
"""list dexstrings, detect_work, res dirs; find risk-related prior analysis"""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
base = r'F:\apk逆向,测试\转转'
for sub in ['dexstrings', 'detect_work', 'res', 'jadx_sel', 'report', 'scripts', 'qiling', 'root']:
    root = os.path.join(base, sub)
    print('====', sub, '====')
    if not os.path.isdir(root):
        print('  (missing)')
        continue
    for f in sorted(os.listdir(root))[:40]:
        p = os.path.join(root, f)
        try:
            sz = os.path.getsize(p)
        except Exception:
            sz = -1
        print('  ', f, sz)