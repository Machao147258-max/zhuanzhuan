# -*- coding: utf-8 -*-
"""dump WebContainerLayout 的 URL 拦截/加载安全逻辑 + IframeChecker"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\webcontainer_security.txt"

TARGETS = [
    "Lcom/zhuanzhuan/module/webview/container/widget/WebContainerLayout;",
    "Lcom/zhuanzhuan/module/webview/container/helper/IframeChecker;",
    "Lcom/zhuanzhuan/module/webview/container/widget/WebContainerLayout$permissionCheckAndInterceptUrl$1;",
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
print(f"[+] saved {out} lines={len(lines)}")