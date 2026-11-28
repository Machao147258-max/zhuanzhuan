#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""所有 dex 中 sput 到 SearchRequestActivityDataManager(activity/d) 的 b 字段"""
import os, sys, io, logging
logging.disable(logging.CRITICAL)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
TARGET = "Li/r0/g1/h/h/activity/d;->b:Ljava/lang/String;"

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
                    if ins.get_name().startswith("sput"):
                        try:
                            out = ins.get_output()
                        except Exception:
                            continue
                        if "activity/d" in out and "b" in out.split("->")[-1][:3]:
                            print("%s | %s :: %s | %s" % (fn, cls.get_name(), meth.get_name(), out[:180]))
            except Exception:
                continue
print("done")