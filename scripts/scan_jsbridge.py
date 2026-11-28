# -*- coding: utf-8 -*-
"""全 dex 扫描 addJavascriptInterface 注册点 (JS Bridge 暴露面)"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\jsbridge_add.txt"

lines = []
for f in sorted(os.listdir(dexdir)):
    if not (f.startswith("classes") and f.endswith(".dex")):
        continue
    try:
        d = DEX(open(os.path.join(dexdir, f), "rb").read())
    except Exception as e:
        print(f"[!] {f}: {e}")
        continue
    for cls in d.get_classes():
        for m in cls.get_methods():
            try:
                bc = m.get_code().get_bc()
            except Exception:
                continue
            for ins in bc.get_instructions():
                op = ins.get_name()
                if op == "invoke-virtual" and "addJavascriptInterface" in ins.get_output():
                    # 找所在方法名
                    lines.append(f"{f} | {cls.get_name()} :: {m.get_name()} | {ins.get_output()}")
                    break

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"[+] addJavascriptInterface sites: {len(lines)}")
for l in lines[:50]:
    print("   ", l)