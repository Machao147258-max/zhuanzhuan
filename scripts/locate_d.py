#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定位 i/r0/g1/h/h/activity/d 在哪个 dex + dump 完整类信息"""
import os, sys, io, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
for fn in sorted(os.listdir(DEXDIR)):
    if not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        if cls.get_name() == "Li/r0/g1/h/h/activity/d;":
            print("FOUND in", fn, "super:", cls.get_superclassname())
            for f in cls.get_fields():
                print("  field:", f.get_name(), f.get_descriptor())
            for m in cls.get_methods():
                print("  method:", m.get_name(), m.get_descriptor()[:80])
print("done")