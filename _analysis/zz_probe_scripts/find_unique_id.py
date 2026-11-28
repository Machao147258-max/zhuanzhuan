# -*- coding: utf-8 -*-
"""搜索 ZHUANZHUAN_UNIQUE_ID 与 loadZZTK/local_use_only_value 的所有 dex 引用。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    from loguru import logger
    logger.remove()
except ImportError:
    pass
from androguard.core.dex import DEX

DEX_DIR = r"F:\apk逆向,测试\转转\dex"
PATTERNS = ("ZHUANZHUAN_UNIQUE_ID", "local_use_only_value", "getDeviceId")

hits = []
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
        for m in cls.get_methods():
            try:
                code = m.get_code()
                if code is None:
                    continue
                for ins in code.get_bc().get_instructions():
                    out = ins.get_output()
                    for pat in PATTERNS:
                        if pat in out:
                            hits.append((fn, cls.get_name(), m.get_name(), m.get_descriptor(), pat, out[:100]))
                            break
            except Exception:
                pass

for h in hits:
    print(f"{h[0]} {h[1]}::{h[2]}{h[3]}  [{h[4]}]  {h[5]}")
print(f"\nTOTAL {len(hits)}")