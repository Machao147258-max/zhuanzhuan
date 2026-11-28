# -*- coding: utf-8 -*-
"""WhitelistVerifyStrategyController 全类 dump + tryToRestoreLoadUrlStrategy 调用点分析"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\whitelist_controller.txt"

TARGET = "Lcom/zhuanzhuan/module/webview/page/WhitelistVerifyStrategyController;"
lines = []

# 1) 全 dex 找调用 tryToRestoreLoadUrlStrategy 的方法
print("[*] searching callers of tryToRestoreLoadUrlStrategy ...")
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
                if "tryToRestoreLoadUrlStrategy" in out_ or "WhitelistVerifyStrategyController" in out_:
                    lines.append(f"CALLER {f} | {cls.get_name()} :: {m.get_name()} | {out_}")
                    break

# 2) dump 目标类全方法
d = DEX(open(os.path.join(dexdir, "classes10.dex"), "rb").read())
cls = d.get_class(TARGET)
if cls is not None:
    lines.append(f"\n===== classes10.dex :: {TARGET} =====")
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
print(f"[+] saved {out} lines={len(lines)}")