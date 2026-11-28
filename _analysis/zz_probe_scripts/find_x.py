# -*- coding: utf-8 -*-
"""提取 i/r0/m1/c/x 类 g() 方法与 DeviceUtil.getDeviceId 相关实现，确认 deviceId 来源。"""
import os, sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    from loguru import logger
    logger.remove()
except ImportError:
    pass
from androguard.core.dex import DEX

DEX_DIR = r"F:\apk逆向,测试\转转\dex"
WANT = {"Li/r0/m1/c/x;", "Li/r0/m1/c/b0;", "Li/r0/m1/c/"}

def dump(m):
    print(f"  M {m.get_name()} {m.get_descriptor()} acc={m.get_access_flags():#x}")
    try:
        code = m.get_code()
        if code is not None:
            for ins in code.get_bc().get_instructions():
                print(f"    {ins.get_name()} {ins.get_output()}")
    except Exception as e:
        print(f"    [code err {e}]")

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
        name = cls.get_name()
        if name.startswith("Li/r0/m1/c/") and (name.count('/') <= 5):
            # 只关心 x 类
            if name == "Li/r0/m1/c/x;":
                print(f"=== {fn} :: {name} ===")
                for m in cls.get_methods():
                    if m.get_name() in ("g", "b", "a", "<clinit>", "<init>"):
                        dump(m)
print("done")