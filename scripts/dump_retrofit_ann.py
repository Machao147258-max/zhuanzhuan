#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提取 SearchService 接口方法的 Retrofit 注解(路径/参数名)"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX
from androguard.core.dex import EncodedValue
from androguard.core.dex import AnnotationSetItem, AnnotationItem

DEX_PATH = r"F:\apk逆向,测试\转转\dex\classes10.dex"
TARGET = "Lcom/zhuanzhuan/search/v3/SearchService;"

d = DEX(open(DEX_PATH, "rb").read())

def val_str(v):
    try:
        enc = v.get_value()
        if isinstance(enc, str):
            return enc
        if isinstance(enc, bytes):
            return enc.decode('utf-8', 'replace')
        return str(enc)
    except Exception as e:
        return "<?%s>" % e

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    # 方法注解在 class annotations (annotations_directory) 里按 method_idx 关联
    ann_dir = cls.get_annotations()
    if ann_dir is None:
        print("no annotations dir")
        continue
    for me in ann_dir.get_method_annotations():
        midx = me.get_method_idx()
        try:
            mname = d.get_method(midx).get_name()
        except Exception:
            mname = "?"
        items = me.get_annotated_items()
        for ann_item in items:
            ann = ann_item.get_annotations()
            # ann is AnnotationSetItem? iterate its entries
            try:
                entries = ann.get_annotations()
            except Exception:
                entries = []
            for e in entries:
                try:
                    aitem = e.get_annotation()
                    cname = None
                    pairs = []
                    try:
                        cname = aitem.get_class_name()
                    except Exception:
                        pass
                    for ev in aitem.get_element_values():
                        try:
                            pairs.append((ev.get_name(), val_str(ev.get_value())))
                        except Exception:
                            pass
                    print("## meth %s | ann %s" % (mname, cname))
                    for k, v in pairs:
                        print("     %s = %s" % (k, v))
                except Exception as ex:
                    print("  ann item err:", ex)
print("done")