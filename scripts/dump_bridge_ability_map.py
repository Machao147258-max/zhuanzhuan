# -*- coding: utf-8 -*-
"""dump s/c (能力方法描述构建) + 搜索 bridge 能力注册表(内部Map)填充点"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\bridge_ability_map.txt"

lines = []
# 1) s/c dump
d10 = DEX(open(os.path.join(dexdir, "classes10.dex"), "rb").read())
for t in ["Li/r0/n0/j1/i/e/a/s/c;", "Li/r0/n0/j1/i/e/a/s/d;", "Li/r0/n0/j1/i/e/a/g;"]:
    cls = d10.get_class(t)
    if cls is None:
        lines.append(f"===== {t} NOT FOUND =====")
        continue
    lines.append(f"===== classes10.dex :: {t} =====")
    for m in cls.get_methods():
        lines.append(f"\n--- {m.get_name()} {m.get_descriptor()} ---")
        try:
            bc = m.get_code().get_bc()
            for ins in bc.get_instructions():
                lines.append("    " + ins.get_name() + " " + ins.get_output())
        except Exception as e:
            lines.append(f"    [no code: {e}]")
    lines.append("\n")

# 2) 找 s/b.a Map 填充点: 谁调用 s/b 的 a(Map) 或 put
print("[*] searching fillers of bridge ability map ...")
for f in sorted(os.listdir(dexdir)):
    if not (f.startswith("classes") and f.endswith(".dex")):
        continue
    d = DEX(open(os.path.join(dexdir, f), "rb").read())
    for cls in d.get_classes():
        for m in cls.get_methods():
            try:
                bc = m.get_code().get_bc()
            except Exception:
                continue
            for ins in bc.get_instructions():
                out_ = ins.get_output()
                if "Li/r0/n0/j1/i/e/a/s/b;->a" in out_ and "put" in out_:
                    lines.append(f"FILLER {f} | {cls.get_name()} :: {m.get_name()} | {out_}")
                    break

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"total lines={len(lines)}")