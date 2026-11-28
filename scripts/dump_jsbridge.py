# -*- coding: utf-8 -*-
"""dump JS Bridge 关键类: 云闪付/腾讯MSE/转转自研 bridge"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\jsbridge_dump.txt"

TARGETS = [
    ("classes5.dex", "Lcom/unionpay/WebViewJavascriptBridge;"),
    ("classes5.dex", "Lcom/tencent/msepay/sdk/activity/WebViewActivity;"),
    ("classes5.dex", "Lcom/tencent/msepay/sdk/activity/LiteWebViewActivity;"),
    ("classes10.dex", "Li/r0/n0/j1/i/e/a/p;"),
]
lines = []
for f, t in TARGETS:
    p = os.path.join(dexdir, f)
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
print(f"[+] saved {out} lines={len(lines)}")