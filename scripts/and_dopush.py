# -*- coding: utf-8 -*-
"""androguard 反编译 DoPushAndWebStartActivity: 定位+DecompilerDAD+指令降级"""
import os, sys, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\and_dopush.txt"
target = "Lcom/wuba/zhuanzhuan/activity/DoPushAndWebStartActivity;"

found = None
for f in sorted(os.listdir(dexdir)):
    if not (f.startswith("classes") and f.endswith(".dex")):
        continue
    p = os.path.join(dexdir, f)
    try:
        d = DEX(open(p, "rb").read())
    except Exception as e:
        print(f"[!] {f}: {e}")
        continue
    try:
        cls = d.get_class(target)
    except Exception as e:
        cls = None
    if cls is not None:
        print(f"[+] class in {f}")
        found = (f, d, cls)
        break
    print(f"[.] {f}: not class def (references only)")

if found is None:
    print("[-] class_def not found")
    sys.exit(1)

f, d, cls = found
lines = []

# 尝试 decompiler
try:
    from androguard.decompiler.decompiler import DecompilerDAD
    d.set_decompiler(DecompilerDAD(d, None))
    src = cls.get_source()
    lines.append("=== DECOMPILED (DAD) ===")
    lines.append(str(src))
    print("[+] decompiled with DAD")
except Exception as e:
    print(f"[!] DAD failed: {e}")
    # 降级：指令级 dump
    lines.append("=== INSTRUCTION DUMP ===")
    for m in cls.get_methods():
        lines.append(f"\n--- {m.get_name()} {m.get_descriptor()} ---")
        try:
            bc = m.get_code().get_bc()
            for ins in bc.get_instructions():
                lines.append("    " + ins.get_name() + " " + ins.get_output())
        except Exception as e2:
            lines.append(f"    [no code: {e2}]")

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"[+] saved -> {out} (lines={len(lines)})")