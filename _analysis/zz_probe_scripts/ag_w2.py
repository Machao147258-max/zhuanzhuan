#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反编译 w (Li/p0/d/y1/w;) 全部方法与字段"""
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
        if cls.get_name() == 'Li/p0/d/y1/w;':
            print("=== DEFINED in %s ===" % p)
            for f in cls.get_fields():
                print("  FIELD:", f.get_access_flags_string(), f.get_name(), f.get_descriptor())
            for m in cls.get_methods():
                print("\n  METHOD:", m.get_name(), m.get_descriptor())
                bc = m.get_code()
                if bc is None:
                    print("    (abstract/native)")
                    continue
                print(bc.get_bc().get_asm())
            break