#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 annotations_off 构造 AnnotationSetItem 解析方法注解"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX, AnnotationSetItem

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes10.dex"
TARGET = "Lcom/zhuanzhuan/search/v3/SearchService;"

d = DEX(open(DEX_PATH, "rb").read())

def encval_str(ev):
    try:
        v = ev.get_value()
        if isinstance(v, str):
            return v
        if isinstance(v, bytes):
            try:
                return v.decode('utf-8')
            except Exception:
                return repr(v)
        return str(v)
    except Exception as e:
        return "<?%s>" % e

# method_idx -> name
def meth_name(midx):
    try:
        m = d.get_method(midx)
        return m.get_name() + m.get_descriptor()
    except Exception:
        return "?"

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    adi = cls.annotations_directory_item
    for ma in adi.method_annotations:
        midx = ma.method_idx
        print("== %s" % meth_name(midx))
        try:
            asi = AnnotationSetItem(d.get_buff(), ma.annotations_off)
        except Exception as e:
            print("   (AnnotationSetItem err %s)" % e)
            continue
        # annotation_off_item is list of AnnotationItem? or raw offs
        off_items = asi.annotation_off_item
        print("   off_items:", type(off_items), len(off_items) if hasattr(off_items, '__len__') else off_items)
print("done")