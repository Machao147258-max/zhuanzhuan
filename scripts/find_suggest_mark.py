#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扫描全部 dex 中 searchSuggestMark / suggestMark 字符串的引用处"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
WANT = ("searchSuggestMark", "suggestMark", "SuggestMark", "zz_apply_session", "sessionStr", "sessionDataMark")

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        for meth in cls.get_methods():
            try:
                code = meth.get_code()
                if code is None:
                    continue
                for ins in code.get_bc().get_instructions():
                    if ins.get_op_value() in (0x1A, 0x1B):
                        s = ins.get_string()
                        if any(w.lower() in s.lower() for w in WANT):
                            print("%s | %s :: %s -> %r" % (fn, cls.get_name(), meth.get_name(), s))
            except Exception:
                continue
print("done")