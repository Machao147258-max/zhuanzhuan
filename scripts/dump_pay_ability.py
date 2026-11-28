# -*- coding: utf-8 -*-
"""dump AlipayAbility/UnionPayAbility 参数语义 + s/b Map 填充源"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\pay_ability.txt"

lines = []
d9 = DEX(open(os.path.join(dexdir, "classes9.dex"), "rb").read())
for t in ["Lcom/zhuanzhuan/module/pay/alipay/AlipayAbility;",
          "Lcom/zhuanzhuan/module/pay/unionpay/UnionPayAbility;"]:
    cls = d9.get_class(t)
    if cls is None:
        lines.append(f"===== {t} NOT FOUND =====")
        continue
    lines.append(f"===== classes9.dex :: {t} =====")
    for m in cls.get_methods():
        lines.append(f"\n--- {m.get_name()} {m.get_descriptor()} ---")
        try:
            bc = m.get_code().get_bc()
            for ins in bc.get_instructions():
                lines.append("    " + ins.get_name() + " " + ins.get_output())
        except Exception as e:
            lines.append(f"    [no code: {e}]")

# q 请求壳字段
d10 = DEX(open(os.path.join(dexdir, "classes10.dex"), "rb").read())
for t in ["Li/r0/n0/j1/i/e/a/q;", "Li/r0/n0/j1/i/e/a/n;"]:
    cls = d10.get_class(t)
    if cls is None:
        lines.append(f"===== {t} NOT FOUND =====")
        continue
    lines.append(f"===== classes10.dex :: {t} =====")
    for m in cls.get_methods():
        if m.get_name() in ("<init>", "a", "b", "c", "d", "e", "f", "g"):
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