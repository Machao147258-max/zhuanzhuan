#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""找对 i/r0/g1/h/h/activity/d;->b 的 sput 写入（sessionStr 来源）"""
import os, sys, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
MARK = "activity/d;->b"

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
                        if MARK in out:
                            print("%s | %s :: %s | %s" % (fn, cls.get_name(), meth.get_name(), out[:160]))
            except Exception:
                continue
sys.stderr.write("done\n")