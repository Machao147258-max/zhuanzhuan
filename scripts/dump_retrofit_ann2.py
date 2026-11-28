#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析 annotations_directory_item 提取 SearchService 方法注解 (Retrofit)"""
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
    if adi is None:
        print("no annotations directory")
        continue
    print("class_annotations:", adi.class_annotations)
    for ma in adi.method_annotations:
        midx = ma.method_idx
        mname = d.get_method(midx).get_name()
        aoff = ma.annotations_off
        # annotations_off 指向 AnnotationSetItem
        asi = d.get_annotation_set(aoff)
        print("== meth[%s] %s  annotations:" % (midx, mname))
        for ann_item in asi.get_annotations():
            ann = ann_item.get_annotation() if hasattr(ann_item, 'get_annotation') else ann_item
            try:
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