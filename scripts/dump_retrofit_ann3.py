#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析 SearchService 每个方法的注解 (Retrofit 注解)"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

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

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    adi = cls.annotations_directory_item
    for ma in adi.method_annotations:
        midx = ma.method_idx
        try:
            mname = d.get_method(midx).get_name()
            mdesc = d.get_method(midx).get_descriptor()
        except Exception:
            mname, mdesc = "?", "?"
        print("== %s %s" % (mname, mdesc))
        try:
            asi = adi.get_annotation_set_item(ma.annotations_off)
        except Exception as e:
            print("   (set err %s)" % e)
            continue
        try:
            ann_items = asi.get_annotations()
        except Exception:
            try:
                ann_items = asi.get_annotation()
            except Exception:
                ann_items = []
        for ai in ann_items:
            try:
                ann = ai.get_annotation()
                aname = ann.get_class_name()
            except Exception:
                aname = "?"
            print("   @%s" % aname)
            try:
                for ev in ann.get_element_values():
                    print("      %s = %s" % (ev.get_name(), encval_str(ev.get_value())))
            except Exception as e:
                print("      (vals err %s)" % e)
print("done")