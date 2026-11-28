# -*- coding: utf-8 -*-
"""dump WebView 白名单核心类指令 (classes10)"""
import os, sys, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\whitelist_core_smali.txt"

TARGETS = [
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/WhiteListManager;",
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/WhitelistValidator;",
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/verifystrategy/MixVerifyStrategy;",
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/verifystrategy/ServerVerifyStrategy;",
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/verifystrategy/WithBlacklistStrategy;",
    "Lcom/zhuanzhuan/module/webview/container/buz/whitelist/verifystrategy/NotAddZZCookieStrategy;",
    "Lcom/zhuanzhuan/module/webview/page/WhitelistVerifyStrategyController;",
]

lines = []
for f in ["classes10.dex"]:
    p = os.path.join(dexdir, f)
    d = DEX(open(p, "rb").read())
    for t in TARGETS:
        cls = d.get_class(t)
        if cls is None:
            lines.append(f"===== {t} :: NOT FOUND =====")
            continue
        lines.append(f"===== {f} :: {t} =====")
        for m in cls.get_methods():
            lines.append(f"\n--- {m.get_name()} {m.get_descriptor()} [acc={m.get_access_flags_string()}] ---")
            try:
                bc = m.get_code().get_bc()
                for ins in bc.get_instructions():
                    lines.append("    " + ins.get_name() + " " + ins.get_output())
            except Exception as e:
                lines.append(f"    [no code: {e}]")

with open(out, "w", encoding="utf-8") as fo:
    fo.write("\n".join(lines))
print(f"[+] saved {out} lines={len(lines)}")