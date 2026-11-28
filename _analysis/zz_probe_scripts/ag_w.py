#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反编译 Li/p0/d/y1/w; 的 b() 方法与字段 (classes10.dex)"""
import sys, io, logging
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX
from androguard.core.analysis.analysis import Analysis

p = r"F:\apk逆向,测试\转转\dex\classes10.dex"
d = DEX(open(p, 'rb').read())
a = Analysis(d)
cls = d.get_class('Li/p0/d/y1/w;')
print("=== FIELDS ===")
for f in cls.get_fields():
    print(" ", f.get_access_flags_string(), f.get_name(), f.get_descriptor())
print("=== METHODS (b) ===")
for meth in cls.get_methods():
    if meth.get_name() == 'b':
        print("METHOD:", meth.get_name(), meth.get_descriptor())
        print(meth.get_code().get_bc().get_asm())