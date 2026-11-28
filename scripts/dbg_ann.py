#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""调试 androguard 注解 API, 提取 SearchService 方法注解"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes10.dex"
TARGET = "Lcom/zhuanzhuan/search/v3/SearchService;"

d = DEX(open(DEX_PATH, "rb").read())

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    print("class:", cls.get_name())
    ann = cls.get_annotations()
    print("  get_annotations() type:", type(ann))
    if isinstance(ann, list):
        print("  len:", len(ann))
        for item in ann[:5]:
            print("   item type:", type(item), item)
    else:
        print("   hasattr methods:", [m for m in dir(ann) if not m.startswith('_')][:30])
        try:
            for me in ann.get_annotations():
                print("   me:", me)
        except Exception as e:
            print("   iter err:", e)
print("done")