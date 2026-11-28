# -*- coding: utf-8 -*-
"""追踪 AbsJsBridge.initBridge 调用点 + abilities/methodMap 注入来源"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\bridge_init_sources.txt"

HIT = "initBridge"
lines = []
for f in sorted(os.listdir(dexdir)):
    if not (f.startswith("classes") and f.endswith(".dex")):
        continue
    try:
        d = DEX(open(os.path.join(dexdir, f), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        for m in cls.get_methods():
            try:
                bc = m.get_code().get_bc()
            except Exception:
                continue
            for ins in bc.get_instructions():
                out_ = ins.get_output()
                if (HIT in out_ and ("initBridge" in out_)) or ("AbsJsBridge;-><init>" in out_):
                    lines.append(f"{f} | {cls.get_name()} :: {m.get_name()} | {out_}")
                    break

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"hits={len(lines)}")
for l in lines[:30]:
    print(" ", l)