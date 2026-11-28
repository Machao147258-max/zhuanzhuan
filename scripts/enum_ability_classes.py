# -*- coding: utf-8 -*-
"""直接枚举能力类: 实现 JsRequest/WebViewReq 参数类 + 被 s/c.a 处理的方法"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\bridge_ability_classes.txt"

# 能力方法参数类型 (request 壳)
REQ_TYPES = [
    "Li/r0/n0/j1/i/e/a/n;",   # JsRequest
    "Li/r0/n0/j1/i/e/a/q;",   # WebViewReq
]
lines = []
seen_classes = set()

for f in sorted(os.listdir(dexdir)):
    if not (f.startswith("classes") and f.endswith(".dex")):
        continue
    try:
        d = DEX(open(os.path.join(dexdir, f), "rb").read())
    except Exception:
        continue
    for cls in d.get_classes():
        cn = cls.get_name()
        for m in cls.get_methods():
            try:
                desc = m.get_descriptor()
            except Exception:
                continue
            for rt in REQ_TYPES:
                if rt in desc and "L" in desc:
                    mname = m.get_name()
                    if mname in ("<init>", "<clinit>"):
                        continue
                    key = (f, cn, mname, desc)
                    if key not in seen_classes:
                        seen_classes.add(key)
                        lines.append(f"{f} | {cn} :: {mname} {desc}")

with open(out, "w", encoding="utf-8") as fo:
    fo.write(f"=== methods with JsRequest/WebViewReq param: {len(lines)} ===\n\n")
    fo.write("\n".join(lines))
print(f"hits={len(lines)}")