# -*- coding: utf-8 -*-
"""Debug: attach zz pid, verbose CLI output."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
def adb(a, t=60):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)
rc, out, err = adb(["shell", "pidof", "com.wuba.zhuanzhuan"], t=15)
pids = out.strip().split()
print("[pids]", pids)
if not pids:
    adb(["shell", "monkey", "-p", "com.wuba.zhuanzhuan", "-c", "android.intent.category.LAUNCHER", "1"], t=30)
    time.sleep(8)
    rc, out, err = adb(["shell", "pidof", "com.wuba.zhuanzhuan"], t=15)
    pids = out.strip().split()
    print("[pids2]", pids)
pid = pids[0]
cmd = ["frida", "-H", "127.0.0.1:27042", "-p", pid, "-l", "test_java_cjs.js", "-q", "-o", "dynharvest/zz_attach_dbg.txt"]
print("[cmd]", cmd)
r = subprocess.run(cmd, capture_output=True, timeout=70)
print("[rc]", r.returncode)
print("[stdout]", (r.stdout or b"").decode("utf-8", "replace")[:1500])
print("[stderr]", (r.stderr or b"").decode("utf-8", "replace")[:1500])
try:
    print("[file]", open("dynharvest/zz_attach_dbg.txt", encoding="utf-8", errors="replace").read()[:1500])
except Exception as e:
    print("[no file]", e)