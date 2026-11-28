#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全局搜索含 'SearchOperationRequestManager' 或 'transfer/search' 调用链的类"""
import os, logging, re
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
KEYS = ("SearchOperationRequestManager", "SearchRecommendRequestManager", "SearchRequestManager")

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        cname = cls.get_name()
        for k in KEYS:
            if k in cname:
                print("CLASS: %s | %s" % (cname, fn))
print("done")