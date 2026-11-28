# -*- coding: utf-8 -*-
"""提取 ServerVerifyStrategy.a() + WithBlacklistStrategy.a() 网络接口与判定"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\serververify_smali.txt"

TARGETS = [
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/verifystrategy/ServerVerifyStrategy;",
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/verifystrategy/WithBlacklistStrategy;",
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/verifystrategy/WithBlacklistStrategy$a;",
]
lines = []
for f in ["classes10.dex"]:
    d = DEX(open(os.path.join(dexdir, f), "rb").read())
    for t in TARGETS:
        cls = d.get_class(t)
        if cls is None:
            lines.append(f"===== {t} NOT FOUND =====")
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