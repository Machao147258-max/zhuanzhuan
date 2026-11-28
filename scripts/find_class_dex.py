#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定位指定类所在的 dex 文件"""
import os, logging, sys
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
WANT = [s.strip() for s in sys.argv[1:] if s.strip()]
if not WANT:
    WANT = ["Lr/a0/c;", "Lr/a0/t;", "Lr/a0/o;", "Lr/a0/e;", "Lr/a0/f;"]

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        cname = cls.get_name()
        if cname in WANT:
            print("%s -> %s" % (cname, fn))
print("done")