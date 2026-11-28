#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""调试 MethodAnnotation 对象"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes10.dex"
TARGET = "Lcom/zhuanzhuan/search/v3/SearchService;"

d = DEX(open(DEX_PATH, "rb").read())

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    adi = cls.annotations_directory_item
    ma = adi.method_annotations[0]
    print("MethodAnnotation attrs:", [m for m in dir(ma) if not m.startswith('_')])
    for attr in ("method_idx", "get_method_idx", "annotations_off", "get_annotations_off", "get_obj", "get_raw"):
        if hasattr(ma, attr):
            try:
                v = getattr(ma, attr)
                print("  %s -> %s" % (attr, v() if callable(v) else v))
            except Exception as e:
                print("  %s err %s" % (attr, e))
    # DEX method APIs
    print("DEX method getters:", [m for m in dir(d) if 'method' in m.lower()][:20])
    # try get_annotation_set_item no-arg
    try:
        asi = adi.get_annotation_set_item()
        print("get_annotation_set_item() ->", type(asi))
        print("  attrs:", [m for m in dir(asi) if not m.startswith('_')][:25])
    except Exception as e:
        print("get_annotation_set_item() err:", e)
    break
print("done")