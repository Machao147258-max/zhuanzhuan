#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描所有 dex 中 const-string 引用 '/zz/transfer/search' 等路径的方法"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
WANT_SUB = ("/zz/transfer/search", "/zz/search", "/zz/v2/zzsearch", "zzsearch", "transfer/query")

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        cname = cls.get_name()
        for meth in cls.get_methods():
            try:
                code = meth.get_code()
                if code is None:
                    continue
                for ins in code.get_bc().get_instructions():
                    if ins.get_op_value() in (0x1A, 0x1B):
                        s = ins.get_string()
                        if s.startswith(WANT_SUB) and len(s) < 90 and s.count('/') >= 2:
                            print("%s | %s :: %s -> %r" % (fn, cname, meth.get_name(), s))
            except Exception:
                continue
print("done")