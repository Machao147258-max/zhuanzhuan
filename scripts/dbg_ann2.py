#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""列出 ClassDefItem 注解相关 API"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes10.dex"
TARGET = "Lcom/zhuanzhuan/search/v3/SearchService;"

d = DEX(open(DEX_PATH, "rb").read())

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    print("class attrs with 'annot' or 'method':")
    for m in dir(cls):
        if 'annot' in m.lower() or 'method' in m.lower():
            print("  ", m)
print("--- DEX-level annotation API ---")
for m in dir(d):
    if 'annot' in m.lower():
        print("  DEX.", m)
print("done")