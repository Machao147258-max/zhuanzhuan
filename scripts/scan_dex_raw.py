# -*- coding: utf-8 -*-
import sys, os, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = os.path.join(WS, "zz12185_base.apk")
KEYS = [b"locallog", b"ZLog", b"getCipherKey", b"ZLogKeyChain", b"localSignature", b"signLib"]

with zipfile.ZipFile(APK) as z:
    for n in z.namelist():
        if not n.endswith(".dex"):
            continue
        data = z.read(n)
        found = []
        for k in KEYS:
            idx = 0
            while True:
                i = data.find(k, idx)
                if i < 0:
                    break
                ctx = data[max(0, i-40):i+80]
                found.append(f"{k.decode()}: ...{ctx!r}...")
                idx = i + 1
                if len(found) > 15:
                    break
        if found:
            print(f"=== {n} ({len(data)}B) ===")
            for f in found[:15]:
                print("  ", f[:180])
            print()

# 也列一下 APK 中的 .so 清单（确认是否有 arm64 目录 / signLib 所在）
print("=== so files in APK ===")
with zipfile.ZipFile(APK) as z:
    sos = [n for n in z.namelist() if n.endswith(".so")]
    archs = {}
    for s in sos:
        a = s.split("/")[1] if s.startswith("lib/") and "/" in s else "?"
        archs.setdefault(a, []).append(s)
    for a, lst in archs.items():
        print(f"  [{a}] {len(lst)} so")
    # 打印关键 so 名
    for s in sos:
        b = os.path.basename(s)
        if any(k in b.lower() for k in ("sign", "log", "crypt", "imagepipeline", "fresco")):
            print("  KEY SO:", s)