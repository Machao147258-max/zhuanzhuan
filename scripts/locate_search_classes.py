#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""定位关键 search 相关类所在的 dex, 列出其字段与方法"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEXDIR = r"F:\apk逆向,测试\转转\dex"
WANT_CLASS = [
    "Lcom/zhuanzhuan/search/v3/SearchService;",
    "Lcom/zhuanzhuan/searchresult/sub/ServiceApis;",
    "Lcom/zhuanzhuan/publish/spider/vo/SearchParamVo;",
    "Lcom/zhuanzhuan/publish/spider/vo/SearchParamReqVo;",
    "Lcom/zhuanzhuan/search/v3/GetAllWordsRequest;",
]

for fn in sorted(os.listdir(DEXDIR)):
    if not fn.startswith("classes") or not fn.endswith(".dex"):
        continue
    try:
        d = DEX(open(os.path.join(DEXDIR, fn), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        cname = cls.get_name()
        if cname in WANT_CLASS:
            acc = cls.get_access_flags()
            kind = "interface" if acc & 0x200 else "class"
            print("### %s | %s (%s)" % (cname, fn, kind))
            for f in cls.get_fields():
                print("   field: %s %s" % (f.get_name(), f.get_descriptor()))
            for m in cls.get_methods():
                print("   meth: %s %s%s" % (m.get_name(), m.get_descriptor(), " [static]" if m.get_access_flags() & 0x8 else ""))
print("done")