# -*- coding: utf-8 -*-
"""androguard 指令级 dump DoPushAndWebStartActivity 方法体 (不依赖 jadx/DAD)"""
import os, sys, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\and_dopush_smali.txt"
target = "Lcom/wuba/zhuanzhuan/activity/DoPushAndWebStartActivity;"

found = None
for f in sorted(os.listdir(dexdir)):
    if not (f.startswith("classes") and f.endswith(".dex")):
        continue
    p = os.path.join(dexdir, f)
    try:
        d = DEX(open(p, "rb").read())
    except Exception:
        continue
    try:
        cls = d.get_class(target)
    except Exception:
        cls = None
    if cls is not None:
        print(f"[+] class in {f}")
        found = (f, d, cls)
        break
    print(f"[.] {f}: no")

if found is None:
    print("[-] class_def not found")
    sys.exit(1)

f, d, cls = found
lines = [f"===== {f} :: {target} ====="]

def fmt_op(ins):
    """格式化指令, 解析常量池引用为可读"""
    try:
        name = ins.get_name()
    except Exception:
        name = "?"
    try:
        out = ins.get_output()
    except Exception:
        out = ""
    return f"{name} {out}".strip()

for m in cls.get_methods():
    lines.append(f"\n--- {m.get_name()} {m.get_descriptor()} [acc={m.get_access_flags_string()}] ---")
    try:
        bc = m.get_code().get_bc()
        for ins in bc.get_instructions():
            lines.append("    " + fmt_op(ins))
    except Exception as e:
        lines.append(f"    [no code: {e}]")

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"[+] saved -> {out} (lines={len(lines)})")