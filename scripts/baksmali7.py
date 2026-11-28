# -*- coding: utf-8 -*-
import subprocess, sys, os, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = os.path.join(WS, "zz12185_base.apk")
BAK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\6d495416-f12f-4e44-818b-30e242279412\baksmali-3.0.7.jar"
out = os.path.join(WS, "zz_smali7")
os.makedirs(out, exist_ok=True)
with zipfile.ZipFile(APK) as z:
    z.extract("classes7.dex", WS)
cmd = ["java", "-jar", BAK, "d", os.path.join(WS, "classes7.dex"), "-o", out]
print("RUN:", " ".join(cmd))
p = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
print("rc:", p.returncode)
print((p.stdout or "")[-1000:])
print((p.stderr or "")[-1000:])
# 找 locallog 相关
for root, dirs, files in os.walk(out):
    for f in files:
        if "locallog" in root or ("ZLog" in f and f.endswith(".smali")):
            print(os.path.join(root, f))