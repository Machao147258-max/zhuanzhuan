# -*- coding: utf-8 -*-
"""扫描全部 @AbilityMethodForWeb(Li/r0/n0/j1/i/e/a/f) 注解方法 = JS 能力全集"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\jsbridge_methods_all.txt"

ANN_F = "Li/r0/n0/j1/i/e/a/f;"   # @AbilityMethodForWeb
ANN_E = "Li/r0/n0/j1/i/e/a/e;"   # 第二注解(可能RN)
lines = []
count = 0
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
                anns = m.get_annotations()
            except Exception:
                continue
            if not anns:
                continue
            for (at, av) in anns:
                if at in (ANN_F, ANN_E):
                    # 提取注解参数值
                    name = ""
                    try:
                        for item in av.get_items():
                            k = item[0]
                            if k == "name":
                                name = str(item[1])
                    except Exception:
                        pass
                    lines.append(f"{f} | {cls.get_name()} :: {m.get_name()}{m.get_descriptor()} | ann={at} name={name}")
                    count += 1

with open(out, "w", encoding="utf-8") as fo:
    fo.write(f"=== total ability methods: {count} ===\n\n")
    fo.write("\n".join(lines))
print(f"ability methods: {count}")