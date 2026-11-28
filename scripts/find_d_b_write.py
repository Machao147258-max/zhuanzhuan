#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""找 SearchRequestActivityDataManager.b (i/r0/g1/h/h/activity/d/b) 的 put-static 写入点"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
FIELD = ("L", "i/r0/g1/h/h/activity/d;", "b")

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.endswith(".dex"):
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
                    out = ""
                    try:
                        out = ins.get_output()
                    except Exception:
                        continue
                    if ins.get_name().startswith("sput") and out:
                        # sput-object vX, field
                        parts = out.split(",")
                        if len(parts) >= 2 and "->b" in parts[-1] and "activity/d" in parts[-1]:
                            print("%s | %s :: %s | %s" % (fn, cls.get_name(), meth.get_name(), out[:150]))
            except Exception:
                continue
print("done")