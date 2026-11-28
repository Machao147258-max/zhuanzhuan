# -*- coding: utf-8 -*-
"""Grep device captured log + logcat for SplashActivity/checkLogin/Cursor/FAILED lines."""
import subprocess, io, sys, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(a, t=60):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception as e:
        return -1, "", str(e)

adb(["connect", "127.0.0.1:16416"])
# pull captured log to local for grep (safer than shell grep escaping)
rc, out, err = adb(["pull", "/data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt", r"dynharvest/utp_v4_captured.txt"])
print("[pull]", rc, err.strip()[:200])
rc, out, err = adb(["logcat", "-d", "-t", "3000", "LSP-U:V", "*:S"])
with open(r"dynharvest/utp_v4_logcat.txt", "w", encoding="utf-8", errors="replace") as f:
    f.write(out)
print("[logcat saved]", len(out))