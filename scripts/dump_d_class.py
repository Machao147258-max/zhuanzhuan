#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""读 classes10 的 i/r0/g1/h/h/activity/d 类：父类 + 字段 + 方法，找 b 赋值"""
import sys, io, logging
logging.disable(logging.CRITICAL)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from androguard.core.dex import DEX

d = DEX(open(r"F:\apk逆向,测试\转转\dex\classes10.dex", "rb").read())
for cls in d.get_classes():
    if cls.get_name() == "Li/r0/g1/h/h/activity/d;":
        print("super:", cls.get_superclassname())
        for f in cls.get_fields():
            print("field:", f.get_name(), f.get_descriptor())
        # 找方法中含 'b' 或 session 相关
        for m in cls.get_methods():
            nm = m.get_name()
            if 'b' in nm or 'session' in nm.lower() or 'Session' in nm:
                print("method:", nm, m.get_descriptor())
print("done")