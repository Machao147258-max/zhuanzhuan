#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描所有 dex 的 string_ids 找 i.p0.d.y1.w / b0 (低层, 无日志)"""
import sys, io, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

WANT = {'Li/p0/d/y1/w;', 'Li/p0/d/y1/b0;', 'Li/p0/d/y1/'}
for n in range(1, 11):
    p = r"F:\apk逆向,测试\转转\dex\classes%d.dex" % n
    try:
        d = DEX(open(p, 'rb').read())
    except Exception as e:
        print(p, 'ERR', e); continue
    found = set()
    for s in d.get_strings():
        if s.startswith('Li/p0/d/y1/'):
            found.add(s)
    if found:
        print("== %s ==" % p)
        for s in sorted(found):
            print("  ", s)
        # 反编译 w / b0
        for cls in d.get_classes():
            n2 = cls.get_name()
            if n2 in ('Li/p0/d/y1/w;', 'Li/p0/d/y1/b0;'):
                print("\n==== %s methods ====" % n2)
                for meth in cls.get_methods():
                    print("  METHOD:", meth.get_name(), meth.get_descriptor())
