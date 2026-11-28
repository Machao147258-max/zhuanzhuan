#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""找 getBuySearchSuggest / getGuessSearchWord 的调用点"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
KEYS = ("getBuySearchSuggest", "getGuessSearchWord", "getRecommendSearchWord", "getSearchRecord", "searchSuggest")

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
                    out = ins.get_output() if hasattr(ins, 'get_output') else ''
                    for k in KEYS:
                        if k in out:
                            print("%s | %s :: %s -> %s" % (fn, cls.get_name(), meth.get_name(), out[:130]))
            except Exception:
                continue
print("done")