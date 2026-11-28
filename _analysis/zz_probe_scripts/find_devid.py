# -*- coding: utf-8 -*-
"""搜索实现 Lcom/zhuanzhuan/util/interf/DeviceUtil; 的类 (getDeviceId 实现)。"""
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
    except Exception:
        continue
    for cls in d.get_classes():
        try:
            impls = cls.get_interfaces()
        except Exception:
            continue
        if impls and "Lcom/zhuanzhuan/util/interf/DeviceUtil;" in impls:
            print(f"== {fn} :: {cls.get_name()} implements DeviceUtil")
            for m in cls.get_methods():
                if m.get_name() in ("getDeviceId", "deviceId", "getDeviceID"):
                    print(f"  M {m.get_name()} {m.get_descriptor()} acc={m.get_access_flags():#x}")
                    try:
                        code = m.get_code()
                        if code is not None:
                            for ins in code.get_bc().get_instructions():
                                print(f"    {ins.get_name()} {ins.get_output()}")
                    except Exception as e:
                        print(f"    [code err {e}]")
print("done")