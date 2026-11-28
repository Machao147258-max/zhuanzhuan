# -*- coding: utf-8 -*-
"""搜索 Li/f/a/a/a; 中的 p1 方法 (SignInterceptor 调用的 p1(sb, int))。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    from loguru import logger
    logger.remove()
except ImportError:
    pass
from androguard.core.dex import DEX

DEX_DIR = r"F:\apk逆向,测试\转转\dex"
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith(".dex"):
        continue
    p = os.path.join(DEX_DIR, fn)
    try:
        with open(p, 'rb') as f:
            d = DEX(f.read())
    except Exception as e:
        continue
    for cls in d.get_classes():
        if cls.get_name() != "Li/f/a/a/a;":
            continue
        print(f"== {fn} {cls.get_name()} has {len(list(cls.get_methods()))} methods")
        for m in cls.get_methods():
            if m.get_name() == "p1":
                print(f"  FOUND p1 {m.get_descriptor()} acc={m.get_access_flags():#x}")
                try:
                    code = m.get_code()
                    if code is not None:
                        for ins in code.get_bc().get_instructions():
                            print(f"    {ins.get_name()} {ins.get_output()}")
                except Exception as e:
                    print(f"    [code err {e}]")
print("done")