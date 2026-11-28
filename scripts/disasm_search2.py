#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反汇编 classes8 Li/r0/n0/l/a; 提取 search 请求参数构建"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes8.dex"
TARGET_CLASSES = ("Li/r0/n0/l/a;",)

d = DEX(open(DEX_PATH, "rb").read())

def disasm(meth, limit=400):
    code = meth.get_code()
    if code is None:
        print("  (no code)")
        return
    print("  registers=%d ins=%d args=%s" % (code.get_registers_size(), code.get_ins_size(), meth.get_descriptor()))
    bc = code.get_bc()
    n = 0
    for ins in bc.get_instructions():
        try:
            print("    0x%04x  %-52s | %s" % (ins.get_offset(), ins.get_name(), ins.get_output()))
        except Exception:
            print("    ?", ins)
        n += 1
        if n >= limit:
            print("    ... (truncated at %d)" % limit)
            break

for cls in d.get_classes():
    cname = cls.get_name()
    if cname != TARGET_CLASSES[0]:
        continue
    print("### ", cname)
    for meth in cls.get_methods():
        if meth.get_name() in ("intercept", "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k"):
            print("== %s %s%s" % (cname, meth.get_name(), meth.get_descriptor()))
            disasm(meth)