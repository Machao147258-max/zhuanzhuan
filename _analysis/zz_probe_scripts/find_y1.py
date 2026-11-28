# -*- coding: utf-8 -*-
"""定位 Li/p0/d/y1/w; 与 Li/p0/d/y1/b0; 并 dump 方法字节码。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    from loguru import logger
    logger.remove()
except ImportError:
    pass
from androguard.core.dex import DEX

DEX_DIR = r"F:\apk逆向,测试\转转\dex"
WANT = {"Li/p0/d/y1/w;", "Li/p0/d/y1/b0;"}

for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith(".dex"):
        continue
    p = os.path.join(DEX_DIR, fn)
    try:
        with open(p, 'rb') as f:
            d = DEX(f.read())
    except Exception as e:
        print(f"[ERR] {fn}: {e}")
        continue
    for cls in d.get_classes():
        name = cls.get_name()
        if name in WANT:
            print(f"=== {fn} :: {name} (access={cls.get_access_flags():#x}) ===")
            for m in cls.get_methods():
                print(f"  M {m.get_name()} {m.get_descriptor()} acc={m.get_access_flags():#x}")
                try:
                    code = m.get_code()
                    if code is not None:
                        for ins in code.get_bc().get_instructions():
                            print(f"    {ins.get_name()} {ins.get_output()}")
                except Exception as e:
                    print(f"    [code err {e}]")
            for f in cls.get_fields():
                print(f"  F {f.get_name()} {f.get_descriptor()}")
            print()
print("done")