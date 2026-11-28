# -*- coding: utf-8 -*-
# 从 zz12185_base.apk 提取 ZLogConceal 相关 smali 确认方法签名
import subprocess, sys, os, glob, zipfile, shutil
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = os.path.join(WS, "zz12185_base.apk")
BAKSMALI = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\f126b1c2-a78f-46a3-bf1f-97346d849244\baksmali-3.0.7.jar"

# 1. 先只解出 classes.dex 列表
outdir = os.path.join(WS, "zz_dex")
os.makedirs(outdir, exist_ok=True)
with zipfile.ZipFile(APK) as z:
    dexes = [n for n in z.namelist() if n.startswith("classes") and n.endswith(".dex")]
    print("dex files:", dexes)
    for d in dexes:
        z.extract(d, outdir)

# 2. baksmali 反编译所有 dex（若 classes*.dex 已存在则跳过已反编译的）
smali_out = os.path.join(WS, "zz_smali")
os.makedirs(smali_out, exist_ok=True)
for dex in dexes:
    dex_path = os.path.join(outdir, dex)
    target = os.path.join(smali_out, dex.replace(".dex", ""))
    if os.path.isdir(target):
        print("skip (done):", dex)
        continue
    cmd = ["java", "-jar", BAKSMALI, "d", dex_path, "-o", target]
    print("RUN:", " ".join(cmd))
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    print("rc:", p.returncode, (p.stdout or "")[-500:], (p.stderr or "")[-500:])

# 3. 查找 locallog 目录
import fnmatch
hits = []
for root, dirs, files in os.walk(smali_out):
    for f in files:
        if f.endswith(".smali") and ("locallog" in root or "ZLog" in f):
            hits.append(os.path.join(root, f))
print("=== ZLog related smali ===")
for h in hits[:50]:
    print(h)