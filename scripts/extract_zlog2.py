# -*- coding: utf-8 -*-
# 优化：先在 dex 中二进制定位 locallog/ZLog 字符串，只反编译相关 dex
import subprocess, sys, os, zipfile, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = os.path.join(WS, "zz12185_base.apk")
BAKSMALI = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\f126b1c2-a78f-46a3-bf1f-97346d849244\baksmali-3.0.7.jar"
outdir = os.path.join(WS, "zz_dex2")
os.makedirs(outdir, exist_ok=True)

needles = [b"locallog", b"ZLogConceal", b"ZLogKeyChain", b"getCipherKey"]
with zipfile.ZipFile(APK) as z:
    dexes = [n for n in z.namelist() if n.startswith("classes") and n.endswith(".dex")]
    print("total dex:", len(dexes))
    candidates = []
    for d in dexes:
        data = z.read(d)
        found = [n.decode() for n in needles if n in data]
        if found:
            print(f"  {d}: HIT {found}")
            zp = os.path.join(outdir, d)
            if not os.path.exists(zp):
                with open(zp, "wb") as fh:
                    fh.write(data)
            candidates.append((d, zp))
    if not candidates:
        print("NO locallog in any classes*.dex - maybe in splits?")
        # 也检查 lib/ 里是否有 JNI 导出
        for n in z.namelist():
            if n.startswith("lib/") and n.endswith(".so") and ("sign" in n.lower() or "log" in n.lower() or "crypt" in n.lower()):
                print("  candidate so:", n)

# 只反编译候选 dex 中含 local log 的部分：先全量反编译候选 dex，但只输出 locallog 相关 smali
smali_out = os.path.join(WS, "zz_smali2")
os.makedirs(smali_out, exist_ok=True)
for dex, zp in candidates:
    tag = dex.replace(".dex", "")
    target = os.path.join(smali_out, tag)
    if os.path.isdir(target):
        print("skip done:", dex)
    else:
        cmd = ["java", "-jar", BAKSMALI, "d", zp, "-o", target]
        print("RUN baksmali:", dex)
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        print("  rc:", p.returncode, (p.stderr or "")[-300:])

# 输出 locallog 相关文件
for root, dirs, files in os.walk(smali_out):
    if "locallog" in root:
        for f in files:
            pth = os.path.join(root, f)
            print("SMALI:", pth.replace(WS, "."))