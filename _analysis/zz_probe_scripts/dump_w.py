# -*- coding: utf-8 -*-
"""dump i/p0/d/y1/w 类 (SignUtil.getDeviceId 的 w.b() 实现) + i/p0/d/y1/b0 (context 提供者)。"""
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
    except Exception:
        continue
    for cls in d.get_classes():
        if cls.get_name() not in WANT:
            continue
        print(f"=== {fn} :: {cls.get_name()} ===")
        for f in cls.get_fields():
            print(f"  F {f.get_name()} {f.get_descriptor()}")
        for m in cls.get_methods():
            print(f"  M {m.get_name()} {m.get_descriptor()} acc={m.get_access_flags():#x}")
            try:
                code = m.get_code()
                if code is not None:
                    for ins in code.get_bc().get_instructions():
                        print(f"    {ins.get_name()} {ins.get_output()}")
            except Exception as e:
                print(f"    [code err {e}]")
print("done")