#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""轻量定位: 遍历 dex 所有方法 code 中的 const-string 指令, 找出引用 /zz/transfer/search 系列字符串的方法"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
WANT = ("/zz/transfer/search", "/zz/transfer/searchSuggest",
        "/zz/transfer/query", "getsearchrecordv2", "/zz/transfer/tinyToLong")

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    path = os.path.join(DEXDIR, fn)
    try:
        d = DEX(open(path, "rb").read())
    except Exception as e:
        print("parse err", fn, e)
        continue
    for cls in d.get_classes():
        cname = cls.get_name()
        for meth in cls.get_methods():
            try:
                code = meth.get_code()
                if code is None:
                    continue
                bc = code.get_bc()
                for ins in bc.get_instructions():
                    op = ins.get_op_value()
                    if op in (0x1A, 0x1B):  # const-string / const-string/jumbo
                        s = ins.get_string()
                        if s in WANT:
                            print("%s | %s :: %s  ->  %s" % (fn, cname, meth.get_name(), s))
            except Exception:
                continue
print("done")
