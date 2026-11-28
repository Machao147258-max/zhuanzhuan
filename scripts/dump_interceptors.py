#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dump classes10 中 i/r0/q0/c/* 拦截器的字符串常量与 header 操作"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

d = DEX(open(r"F:\apk逆向,测试\转转\dex\classes10.dex", "rb").read())
want = ["Li/r0/q0/c/a;", "Li/r0/q0/c/b;", "Li/r0/q0/c/c;", "Li/r0/q0/c/d;"]

W = ("zZ", "zz", "sign", "Sign", "time", "Time", "header", "Header", "token", "Token")
for cls in d.get_classes():
    if cls.get_name() not in want:
        continue
    print("==== %s ====" % cls.get_name())
    for meth in cls.get_methods():
        try:
            code = meth.get_code()
        except Exception:
            continue
        if code is None:
            continue
        strs = set()
        try:
            for ins in code.get_bc().get_instructions():
                if ins.get_op_value() in (0x1A, 0x1B):
                    s = ins.get_string()
                    if any(w in s for w in W) and len(s) < 60:
                        strs.add(s)
        except Exception:
            pass
        if strs:
            print("  %s: %s" % (meth.get_name(), sorted(strs)))
print("done")