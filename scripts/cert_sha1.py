#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提取 APK 证书并计算 SHA1 指纹"""
import sys, io, os, zipfile, subprocess, hashlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
if not os.path.exists(APK):
    # 找候选
    for root, dirs, files in os.walk(r"F:\apk逆向,测试\转转"):
        for f in files:
            if f.endswith(".apk") and "12.13" in f:
                APK = os.path.join(root, f)
                break
print("APK:", APK, os.path.exists(APK))
if not os.path.exists(APK):
    sys.exit(1)

z = zipfile.ZipFile(APK)
cert_path = None
for n in z.namelist():
    if n.upper().endswith((".RSA", ".DSA", ".EC")):
        cert_path = n
        break
print("cert entry:", cert_path)
out = os.path.join(r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6", "cert.bin")
open(out, "wb").write(z.read(cert_path))
print("saved", out)

# keytool
try:
    r = subprocess.run(["keytool", "-printcert", "-file", out], capture_output=True, text=True)
    print(r.stdout[:2500])
    if r.stderr:
        print("ERR:", r.stderr[:300])
except Exception as e:
    print("keytool err", e)

# openssl pkcs7
try:
    r = subprocess.run(["openssl", "pkcs7", "-inform", "DER", "-in", out, "-print_certs", "-noout"], capture_output=True, text=True)
    print("OPENSSL:", r.stdout[:500], r.stderr[:200])
except Exception as e:
    print("openssl err", e)