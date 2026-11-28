import zipfile, os, shutil, subprocess, sys

WORK = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
SRC_APK = os.path.join(WORK, "module_patched.apk")
NEW_APK = os.path.join(WORK, "module_patched2.apk")
DEX = os.path.join(WORK, "mod_build2", "dex", "classes.dex")

# 1. copy APK and replace classes.dex preserving zip alignment (STORED for dex)
shutil.copy(SRC_APK, NEW_APK)
with zipfile.ZipFile(SRC_APK, "r") as zin, zipfile.ZipFile(NEW_APK, "w") as zout:
    with open(DEX, "rb") as f:
        new_dex = f.read()
    for item in zin.infolist():
        if item.filename == "classes.dex":
            continue
        zout.writestr(item, zin.read(item.filename))
    # add new classes.dex STORED (aligned 0)
    zout.writestr(zipfile.ZipInfo("classes.dex"), new_dex, compress_type=zipfile.ZIP_STORED)
print("APK rebuilt:", NEW_APK, os.path.getsize(NEW_APK))

# 2. verify new classes.dex inside
with zipfile.ZipFile(NEW_APK) as z:
    info = z.getinfo("classes.dex")
    print("classes.dex inside:", info.file_size, "compress_type:", info.compress_type)
    data = z.read("classes.dex")
print("contains IXposedMod definition bytes:", b"IXposedMod" in data)

# 3. apksigner sign
APKSIGNER = r"D:\androidsdk\Sdk\build-tools\37.0.0\apksigner.bat"
KS = r"C:\Users\20751\.android\debug.keystore"
SIGNED = os.path.join(WORK, "module_patched2_signed.apk")
cmd = [APKSIGNER, "sign", "--ks", KS, "--ks-pass", "pass:android", "--ks-key-alias",
       "androiddebugkey", "--v1-signing-enabled", "true", "--v2-signing-enabled", "true",
       "--v3-signing-enabled", "true", "--out", SIGNED, NEW_APK]
print("RUN:", " ".join(cmd))
r = subprocess.run(cmd, capture_output=True)
print(r.stdout.decode("utf-8", "replace")[-2000:])
print(r.stderr.decode("utf-8", "replace")[-2000:])
print("apksigner exit:", r.returncode)
print("SIGNED:", SIGNED, os.path.getsize(SIGNED) if os.path.exists(SIGNED) else "MISSING")
# verify
rv = subprocess.run([APKSIGNER, "verify", "--print-certs", SIGNED], capture_output=True)
print(rv.stdout.decode("utf-8", "replace")[-2000:])
print(rv.stderr.decode("utf-8", "replace")[-1000:])