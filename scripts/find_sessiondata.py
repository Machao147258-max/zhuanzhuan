#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定位 sessionData 的生成/赋值逻辑"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
WANT = ("sessionData", "getSessionData", "session_data", "sessionData=")

# 1. 在字符串池里找 sessionData 相关字符串引用点
for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        cname = cls.get_name()
        if 'search' not in cname.lower() and 'session' not in cname.lower():
            continue
        for meth in cls.get_methods():
            try:
                code = meth.get_code()
                if code is None:
                    continue
                for ins in code.get_bc().get_instructions():
                    if ins.get_op_value() in (0x1A, 0x1B):
                        s = ins.get_string()
                        if s in ("sessionData", "getSessionData") or s.startswith("session"):
                            print("%s | %s :: %s -> %r" % (fn, cname, meth.get_name(), s))
            except Exception:
                continue
print("done-str")
print()
# 2. 类名含 session 的
for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        cname = cls.get_name()
        if 'session' in cname.lower():
            print("CLS: %s | %s" % (cname, fn))
print("done-cls")