# -*- coding: utf-8 -*-
import subprocess, sys, os, zipfile, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = os.path.join(WS, "zz12185_base.apk")

# 找所有可用 baksmali
cands = []
for pat in [r"C:\Users\20751\Desktop\cyberstrikeai\**\baksmali*.jar",
            r"D:\**\baksmali*.jar", r"D:\zzre\**\*.jar"]:
    cands += glob.glob(pat, recursive=True)
print("baksmali candidates:")
for c in cands:
    print("  ", c, os.path.getsize(c) if os.path.exists(c) else "?")

# 尝试逐个
for c in cands:
    if not os.path.exists(c):
        continue
    out = os.path.join(WS, "zz_smali7")
    cmd = ["java", "-jar", c, "d", APK, "-o", out, "--use-locators"]
    # 只对 classes7.dex? baksmali 不能单 dex 入 apk
    # 改为先解出 classes7.dex 再单文件反编译
    dex7 = os.path.join(WS, "classes7.dex")
    if not os.path.exists(dex7):
        with zipfile.ZipFile(APK) as z:
            z.extract("classes7.dex", WS)
    out2 = os.path.join(WS, "zz_smali7b")
    cmd2 = ["java", "-jar", c, "d", dex7, "-o", out2]
    print("TRY:", " ".join(cmd2))
    try:
        p = subprocess.run(cmd2, capture_output=True, text=True, timeout=900)
        print("  rc:", p.returncode, "out:", (p.stdout or "")[-300:], "err:", (p.stderr or "")[-300:])
        if p.returncode == 0:
            # 列出 locallog
            for root, dirs, files in os.walk(out2):
                if "locallog" in root:
                    for f in files:
                        print("SMALI:", os.path.join(root, f))
            print("USED:", c)
            break
    except Exception as e:
        print("  EXC:", e)