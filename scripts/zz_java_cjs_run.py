# -*- coding: utf-8 -*-
"""Verify frida CLI + CJS script with global Java on systemui (attach -p)."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
def adb(a, t=30):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)
rc, out, err = adb(["shell", "pidof", "com.android.systemui"])
pid = out.strip().split()[0]
print("[pid]", pid)
cmd = ["frida", "-H", "127.0.0.1:27042", "-p", pid, "-l", "test_java_cjs.js", "-q", "-t", "6", "-o", "dynharvest/zz_java_cjs_test.txt"]
print("[cmd6]", " ".join(cmd[:6]))
r = subprocess.run(cmd, capture_output=True, timeout=60)
print("[rc]", r.returncode)
if r.stderr:
    print("[stderr]", r.stderr.decode("utf-8", "replace")[:600])
try:
    print(open("dynharvest/zz_java_cjs_test.txt", encoding="utf-8", errors="replace").read()[:1500])
except FileNotFoundError:
    print("[no output file]")