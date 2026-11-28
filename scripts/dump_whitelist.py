# -*- coding: utf-8 -*-
"""精简: classes10.dex 中 WhiteListConfigHelper + 所有 *VerifyStrategy* 类"""
import os, sys, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\whitelist_cfg_smali.txt"
TARGET = "Lcom/zhuanzhuan/module/webview/init/WhiteListConfigHelper;"

lines = []
d10 = DEX(open(os.path.join(dexdir, "classes10.dex"), "rb").read())

# 1) WhiteListConfigHelper 方法级 dump
cls = d10.get_class(TARGET)
if cls is not None:
    lines.append("===== WhiteListConfigHelper =====")
    for m in cls.get_methods():
        lines.append(f"\n--- {m.get_name()} {m.get_descriptor()} ---")
        try:
            bc = m.get_code().get_bc()
            for ins in bc.get_instructions():
                lines.append("    " + ins.get_name() + " " + ins.get_output())
        except Exception as e:
            lines.append(f"    [no code: {e}]")
else:
    lines.append("[!] WhiteListConfigHelper not in classes10")

# 2) 列出所有含 Verify/White 的类名（classes10）
lines.append("\n\n===== classes10 classes matching Verify|White|Strategy =====")
for c in sorted(cls2.get_name() for cls2 in d10.get_classes()):
    if any(k in c for k in ("Verify", "White", "Strategy", "whitelist")):
        lines.append(c)

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"[+] saved {out} lines={len(lines)}")