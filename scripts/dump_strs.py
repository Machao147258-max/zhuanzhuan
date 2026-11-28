#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dump 指定类方法中的所有字符串常量 (参数名线索)"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes6.dex"
TARGET = "Li/p0/d/u0/c/b;"

d = DEX(open(DEX_PATH, "rb").read())

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    print("###", cls.get_name())
    for meth in cls.get_methods():
        code = meth.get_code()
        if code is None:
            continue
        print("== %s%s" % (meth.get_name(), meth.get_descriptor()))
        for ins in code.get_bc().get_instructions():
            try:
                if ins.get_name().startswith('const-string'):
                    s = ins.get_string()
                    if len(s) < 80 and not s.startswith('L') and not s.startswith('['):
                        print("   str: %r" % s)
            except Exception:
                pass
print("done")