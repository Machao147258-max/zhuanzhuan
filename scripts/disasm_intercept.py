#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反编译 classes8 Li/r0/n0/l/a; 全部方法指令 + 字符串(看 search 请求构造与 sessionData)"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes8.dex"
TARGET = "Li/r0/n0/l/a;"

d = DEX(open(DEX_PATH, "rb").read())

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    print("###", cls.get_name())
    for meth in cls.get_methods():
        code = meth.get_code()
        if code is None:
            continue
        print("== %s%s (ins=%d regs=%d)" % (meth.get_name(), meth.get_descriptor(), code.get_ins_size(), code.get_registers_size()))
        n = 0
        for ins in code.get_bc().get_instructions():
            try:
                print("    %-46s | %s" % (ins.get_name(), ins.get_output()))
            except Exception:
                print("    ?")
            n += 1
            if n > 500:
                print("   ...trunc")
                break
print("done")