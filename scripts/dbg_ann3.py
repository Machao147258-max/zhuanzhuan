#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""打印 AnnotationsDirectoryItem 与 AnnotationSetItem 属性"""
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
    print("AnnotationsDirectoryItem attrs:", [m for m in dir(adi) if not m.startswith('_')])
    # try common names
    for attr in ("method_annotations", "method_annotations_list", "get_annotations", "field_annotations"):
        if hasattr(adi, attr):
            try:
                v = getattr(adi, attr)
                print("attr", attr, "->", type(v), v if not callable(v) else "callable")
            except Exception as e:
                print("attr", attr, "err", e)
    # annotation set example
    try:
        for key in dir(d):
            if 'annotation' in key.lower() and 'set' in key.lower():
                print("  DEX.", key)
    except Exception as e:
        print(e)
print("done")