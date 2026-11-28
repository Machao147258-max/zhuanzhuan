# -*- coding: utf-8 -*-
"""Push v4 config, restart zhitong, observe logcat for hook registration + business calls."""
import subprocess, io, sys, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

def adb(a, t=90):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception as e:
        return -1, "", str(e)

adb(["connect", "127.0.0.1:16416"])

# clear old captured log
adb(["shell", "rm", "-f", "/data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt"])
# push config
rc, out, err = adb(["push", os.path.join(W, "zz_cfg_v4.json"), "/data/local/tmp/lsp_universal/config.json"], t=60)
print("[push]", rc, out.strip(), err.strip()[:200])
# verify BOM-free
rc, o, e = adb(["shell", "head", "-c", "8", "/data/local/tmp/lsp_universal/config.json", "|", "xxd"])
print("[cfg head]", o.strip())

# force-stop + restart zhitong
adb(["shell", "am", "force-stop", "net.unitepower.zhitong"])
time.sleep(1)
rc, o, e = adb(["shell", "am", "start", "-n", "net.unitepower.zhitong/.login.SplashActivity"])
print("[start]", o.strip()[:200], e.strip()[:200])
time.sleep(8)

# check process + logcat for LSP-U registration
rc, o, e = adb(["shell", "pidof", "net.unitepower.zhitong"])
print("[pidof]", o.strip())
rc, o, e = adb(["logcat", "-d", "-t", "1200", "LSP-U:V", "*:S"])
print("[logcat LSP-U lines]", len(o.splitlines()))
for l in o.splitlines():
    if any(k in l for k in ["GenericHook", "FAILED", "ERROR", "SplashActivity", "checkLogin", "putString", "getColumnNames", "moveToNext"]):
        print(l[:260])