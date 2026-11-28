#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""androguard 反编译 i.p0.d.y1.w / b0 (classes5/10.dex)"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from androguard.core.dex import DEX

def show(dex_path, cls_name):
    print("== %s in %s ==" % (cls_name, dex_path))
    d = DEX(open(dex_path, 'rb').read())
    for cls in d.get_classes():
        if cls.get_name() == cls_name:
            print(cls.get_source() if hasattr(cls, 'get_source') else '')
            break
    print()

for p in [r"F:\apk逆向,测试\转转\dex\classes5.dex", r"F:\apk逆向,测试\转转\dex\classes10.dex"]:
    try:
        show(p, 'Li/p0/d/y1/w;')
    except Exception as e:
        print(p, 'ERR w:', e)
    try:
        show(p, 'Li/p0/d/y1/b0;')
    except Exception as e:
        print(p, 'ERR b0:', e)