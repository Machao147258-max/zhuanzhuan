# -*- coding: utf-8 -*-
"""全量搜索 dex const-string 中 device 相关字符串(header/参数名)。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    from loguru import logger
    logger.remove()
except ImportError:
    pass
from androguard.core.dex import DEX

DEX_DIR = r"F:\apk逆向,测试\转转\dex"
KEYS = ("deviceId", "device_id", "DeviceId", "deviceid", "device-info", "deviceInfo",
        "oaid", "Oaid", "OAID", "uuid", "UUID")
seen = {}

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
                    if "const-string" in ins.get_name():
                        out = ins.get_output()
                        for k in KEYS:
                            if k in out and len(out) < 80:
                                key = (cls.get_name(), m.get_name())
                                seen.setdefault(key, (out, fn))
                                break
            except Exception:
                pass

for (cname, mname), (s, fn) in sorted(seen.items()):
    print(f"{fn} {cname}::{mname} -> {s.strip()}")
print(f"\nTOTAL: {len(seen)}")