#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""低噪音 androguard: 列出 classes5/10 中含 y1 的类名, 并反编译 w/b0"""
import sys, io, logging
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
logging.disable(logging.DEBUG)
from androguard.core.dex import DEX

def find(dex_path, needle='y1'):
    print("== classes containing '%s' in %s ==" % (needle, dex_path))
    d = DEX(open(dex_path, 'rb').read())
    hits = []
    for cls in d.get_classes():
        n = cls.get_name()
        if needle in n:
            hits.append(n)
    for h in hits:
        print('  ', h)
    return d, hits

for p in [r"F:\apk逆向,测试\转转\dex\classes5.dex", r"F:\apk逆向,测试\转转\dex\classes10.dex"]:
    d, hits = find(p)
    for h in hits:
        if h in ('Li/p0/d/y1/w;', 'Li/p0/d/y1/b0;'):
            print("\n==== %s ====" % h)
            for meth in d.get_class(h).get_methods():
                print("METHOD:", meth.get_name(), meth.get_descriptor())
                bc = meth.get_code()
                if bc is None:
                    continue
                print(bc.get_bc().get_asm())