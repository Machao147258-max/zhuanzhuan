#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反汇编指定类的方法, 提取 search/searchSuggest 请求的参数构建"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes6.dex"
TARGET_CLASSES = ("Li/p0/d/u0/c/b;",)

d = DEX(open(DEX_PATH, "rb").read())

def disasm(meth):
    code = meth.get_code()
    if code is None:
        print("  (no code)")
        return
    print("  registers=%d ins=%d" % (code.get_registers_size(), code.get_ins_size()))
    bc = code.get_bc()
    for ins in bc.get_instructions():
        try:
            print("    0x%04x  %-52s | %s" % (ins.get_offset(), ins.get_name(), ins.get_output()))
        except Exception:
            print("    ?", ins)

for cls in d.get_classes():
    cname = cls.get_name()
    if cname not in TARGET_CLASSES:
        continue
    print("### ", cname)
    for meth in cls.get_methods():
        print("== %s %s%s" % (cname, meth.get_name(), meth.get_descriptor()))
        disasm(meth)