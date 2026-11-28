# -*- coding: utf-8 -*-
"""提取 3 个 AbsJsBridge 子类的 JS 注入名 + onNativeMethodCall 实现"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\bridge_impls.txt"

TARGETS = [
    ("classes9.dex", "Lcom/zhuanzhuan/module/rn/bridge/RNBridge;"),
    ("classes8.dex", "Li/r0/n0/d0/a/b;"),
    ("classes10.dex", "Li/r0/n0/j1/i/e/a/l;"),
    ("classes10.dex", "Lcom/zhuanzhuan/module/webview/container/buz/bridge/protocol/AbsJsBridge;"),
    ("classes10.dex", "Lcom/zhuanzhuan/module/webview/container/buz/bridge/InvokeParam;"),
]
lines = []
for f, t in TARGETS:
    p = os.path.join(dexdir, f)
    if not os.path.exists(p):
        lines.append(f"===== {f} MISSING, try other class...")
        continue
    d = DEX(open(p, "rb").read())
    cls = d.get_class(t)
    if cls is None:
        lines.append(f"===== {f} :: {t} NOT FOUND =====")
        continue
    lines.append(f"===== {f} :: {t} =====")
    for m in cls.get_methods():
        lines.append(f"\n--- {m.get_name()} {m.get_descriptor()} ---")
        try:
            bc = m.get_code().get_bc()
            for ins in bc.get_instructions():
                lines.append("    " + ins.get_name() + " " + ins.get_output())
        except Exception as e:
            lines.append(f"    [no code: {e}]")

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"saved {out} lines={len(lines)}")