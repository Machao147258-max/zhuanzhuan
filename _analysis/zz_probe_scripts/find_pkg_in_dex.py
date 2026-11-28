#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 dex 中查找类 i.p0.d.y1.w 与 i.p0.d.y1.b0 所在文件"""
import os, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
dexdir = r"F:\apk逆向,测试\转转\dex"
for f in sorted(os.listdir(dexdir)):
    p = os.path.join(dexdir, f)
    if not f.endswith('.dex'):
        continue
    try:
        data = open(p, 'rb').read()
    except Exception as e:
        print(f, 'ERR', e); continue
    # 搜索 UTF 变体: Lp0/d/y1/w; 可能出现 nop(0x00) 分隔（修正UTF）
    for pat in [b'Lp0/d/y1/w;', b'p0/d/y1/w', b'Lp0/d/y1/b0;', b'p0/d/y1/b0']:
        if pat in data:
            print(f, pat.decode())