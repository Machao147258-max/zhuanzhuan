#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""找 Li/p0/d/y1/w; 与 b0 的真正定义处并反编译 b()/a 字段"""
import sys, io, logging
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

for n in range(1, 11):
    p = r"F:\apk逆向,测试\转转\dex\classes%d.dex" % n
    try:
        d = DEX(open(p, 'rb').read())
    except Exception:
        continue
    for cls in d.get_classes():
        cn = cls.get_name()
        if cn in ('Li/p0/d/y1/w;', 'Li/p0/d/y1/b0;'):
            print("=== %s DEFINED in %s ===" % (cn, p))
            for f in cls.get_fields():
                print("  FIELD:", f.get_access_flags_string(), f.get_name(), f.get_descriptor())
            for m in cls.get_methods():
                print("  METHOD:", m.get_name(), m.get_descriptor())
                bc = m.get_code()
                if bc is None:
                    continue
                print(bc.get_bc().get_asm())