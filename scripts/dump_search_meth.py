#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提取引用 /zz/transfer/search 的方法的完整指令序列+字符串常量（参数名线索）"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes8.dex"
TARGET = "Li/r0/n0/l/a;"

d = DEX(open(DEX_PATH, "rb").read())

def show(meth, maxins=800):
    code = meth.get_code()
    if code is None:
        return
    print("== %s %s%s" % (meth.get_class_name(), meth.get_name(), meth.get_descriptor()))
    bc = code.get_bc()
    n = 0
    for ins in bc.get_instructions():
        try:
            print("    %-50s | %s" % (ins.get_name(), ins.get_output()))
        except Exception:
            pass
        n += 1
        if n >= maxins:
            print("   ...trunc")
            break

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    for meth in cls.get_methods():
        code = meth.get_code()
        if code is None:
            continue
        # 检查方法里是否含 /zz/transfer/search 常量
        found = False
        for ins in code.get_bc().get_instructions():
            try:
                if ins.get_name().startswith('const-string') and 'search' in ins.get_output():
                    found = True
            except Exception:
                pass
        if found:
            show(meth)
print("done")
