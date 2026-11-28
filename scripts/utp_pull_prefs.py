# -*- coding: utf-8 -*-
"""Pull all zhitong shared_prefs to local, then inspect key files."""
import subprocess, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
DST = os.path.join(W, "dynharvest", "utp_prefs")
os.makedirs(DST, exist_ok=True)

def adb(a, t=60):
    r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
    return r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")

# list names
o, e = adb(["shell", "ls", "/data/user/0/net.unitepower.zhitong/shared_prefs/"])
names = [l.strip() for l in o.splitlines() if l.strip().endswith(".xml")]
print("prefs files:", len(names))
for n in names:
    r = subprocess.run([ADB, "-s", "127.0.0.1:16416", "shell", "cat", "/data/user/0/net.unitepower.zhitong/shared_prefs/" + n],
                       capture_output=True, timeout=60)
    p = os.path.join(DST, n)
    with open(p, "wb") as f:
        f.write(r.stdout)
print("pulled to", DST)

# inspect key files
for n in ["crypto.KEY_256.xml", "Hawk2.xml", "cl_jm_file.xml", "ssoconfigs.xml", "device_id.xml.xml",
          "com.sensorsdata.analytics.android.sdk.SensorsDataAPI.xml", "sso_config_xf.xml", "ct_account_api_sdk.xml",
          "uuid.xml", "sensorsdata.xml"]:
    p = os.path.join(DST, n)
    if os.path.exists(p):
        d = open(p, "rb").read()
        print("\n===== %s (%d B) =====" % (n, len(d)))
        print("head:", d[:48].hex())
        try:
            print(d[:600].decode("utf-8", "replace"))
        except Exception:
            print(d[:600])