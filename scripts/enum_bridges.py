# -*- coding: utf-8 -*-
"""枚举所有 AbsJsBridge 子类 + 接口名常量 + 方法(能力)清单"""
import os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

dexdir = r"F:\apk逆向,测试\转转\jadx_out\resources"
out = r"F:\apk逆向,测试\转转\_analysis\jsbridge_abilities.txt"

ABS = "Lcom/zhuanzhuan/module/webview/container/buz/bridge/protocol/AbsJsBridge;"
lines = []
found = []

for f in sorted(os.listdir(dexdir)):
    if not (f.startswith("classes") and f.endswith(".dex")):
        continue
    try:
        d = DEX(open(os.path.join(dexdir, f), "rb").read())
    except Exception as e:
        print(f"[!] {f}: {e}")
        continue
    for cls in d.get_classes():
        n = cls.get_name()
        try:
            sup = cls.get_superclassname()
            ifaces = cls.get_interfaces()
        except Exception:
            continue
        is_abs = (sup == ABS) or (ABS in ifaces)
        if not is_abs:
            continue
        # 收集: 类名, 接口名常量(字符串 return const), 方法名
        methods = []
        for m in cls.get_methods():
            mname = m.get_name()
            if mname in ("<init>", "<clinit>"):
                continue
            methods.append(mname + m.get_descriptor())
        found.append((f, n, methods))

with open(out, "w", encoding="utf-8") as fo:
    fo.write(f"=== AbsJsBridge subclasses: {len(found)} ===\n\n")
    for f, n, methods in sorted(found, key=lambda x: x[1]):
        fo.write(f"### {f} | {n}\n")
        for m in methods:
            fo.write(f"    {m}\n")
        fo.write("\n")
print(f"[+] bridges: {len(found)}")
for f, n, m in found[:5]:
    print(f"    {f} | {n} | methods={len(m)}")