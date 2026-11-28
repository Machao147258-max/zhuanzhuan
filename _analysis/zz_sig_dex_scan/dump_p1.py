# -*- coding: utf-8 -*-
"""androguard 提取 i/f/a/a/a 类 p1 方法字节码（含常量池字符串提示）。"""
import sys, os
sys.path.insert(0, r'F:\apk逆向,测试\转转')
os.chdir(r'F:\apk逆向,测试\转转')
sys.stdout.reconfigure(encoding='utf-8')
from loguru import logger
logger.remove()
import androguard.core
androguard.core.log = logger
from androguard.core.dex import DEX

DEX_DIR = r'F:\apk逆向,测试\转转\dex'
target_cls = 'Li/f/a/a/a;'
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    try:
        with open(os.path.join(DEX_DIR, fn), 'rb') as f:
            d = DEX(f.read())
    except Exception as e:
        print(fn, 'ERR', e)
        continue
    cls = None
    for c in d.get_classes():
        if c.get_name() == target_cls:
            cls = c
            break
    if cls is None:
        continue
    print(f'FOUND in {fn}')
    for m in cls.get_methods():
        name = m.get_name()
        if 'p1' in name or 'p' in name or 'md5' in name.lower() or 'sign' in name.lower() or 'encrypt' in name.lower():
            print('METHOD:', m.get_name(), m.get_descriptor())
            try:
                code = m.get_code()
                if code is not None:
                    b = code.get_bc()
                    print(b.get_output())
            except Exception as e:
                print('  code err', e)
    # 也 dump 类所有字符串引用附近的常量
    print('--- class strings ---')
    for s in d.get_strings():
        if len(s) < 40 and any(k in s.lower() for k in ['md5', 'sign', 'zzreq', '|', 'utf', 'encrypt']):
            print(' ', s)
    break