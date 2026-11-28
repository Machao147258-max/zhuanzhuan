#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dump FormStringRequest loader (i/r0/q0/e/b) 与 Volley 拦截器链 (i/r0/q0/c/a..d) 的字符串与 header"""
import os, sys, io, logging
logging.disable(logging.CRITICAL)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
WANT_CLS = {"Li/r0/q0/e/b;", "Li/r0/q0/c/a;", "Li/r0/q0/c/b;", "Li/r0/q0/c/c;", "Li/r0/q0/c/d;"}
KEYS = ("zz", "sign", "Sign", "header", "Header", "time", "Time", "token", "Token", "session", "Session", "cookie", "Cookie", "app", "App", "device", "Device", "uuid", "guid")

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        if cls.get_name() not in WANT_CLS:
            continue
        print("==== %s (in %s) ====" % (cls.get_name(), fn))
        for meth in cls.get_methods():
            try:
                code = meth.get_code()
            except Exception:
                continue
            if code is None:
                continue
            strs = set()
            invokes = set()
            try:
                for ins in code.get_bc().get_instructions():
                    try:
                        out = ins.get_output()
                    except Exception:
                        continue
                    if ins.get_op_value() in (0x1A, 0x1B):
                        s = ins.get_string()
                        if any(k in s for k in KEYS) and len(s) < 70:
                            strs.add(s)
                    if ins.get_name().startswith("invoke"):
                        for k in KEYS:
                            if k in out:
                                invokes.add(out.split("->")[0][:60])
                                break
            except Exception:
                pass
            if strs or invokes:
                print("  ::%s" % meth.get_name())
                if strs:
                    print("    strings:", sorted(strs)[:30])
                if invokes:
                    print("    invokes:", sorted(invokes)[:15])
print("done")