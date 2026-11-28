# -*- coding: utf-8 -*-
"""Diagnose attach failure: process alive after attach? server ok? try more targets."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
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
print("[zz pids before]", pids)
pid = pids[0] if pids else None

# test attach with a trivial script (no Java) to isolate anti-Java vs anti-attach
open(os.path.join(W, "trivial.js"), "w", encoding="utf-8").write("console.log('[t] trivial loaded pid=' + Process.id);")
if pid:
    for script in ["trivial.js"]:
        cmd = ["frida", "-H", "127.0.0.1:27042", "-p", pid, "-l", script, "-q", "-o", os.path.join(W, "dynharvest/zz_attach_trivial.txt")]
        r = subprocess.run(cmd, capture_output=True, timeout=40)
        print(f"[attach {script}] rc={r.returncode} out={r.stdout[:200] if r.stdout else ''} err={r.stderr[:200] if r.stderr else ''}")
    time.sleep(1)
    rc, out, err = adb(["shell", "pidof", "com.wuba.zhuanzhuan"], t=15)
    print("[zz pids after attach]", out.strip().split(), "(empty => app crashed/killed)")

# check frida-server process on device
rc, out, err = adb(["shell", "ps", "-A", "|", "grep", "frida"], t=15)
print("[frida-server on dev]", out.strip()[:300])
# check logcat for crash of zz
rc, out, err = adb(["shell", "logcat", "-d", "-t", "200"], t=25)
lines = [l for l in out.splitlines() if ("zhuanzhuan" in l or "SIGSEGV" in l or "FATAL" in l or "DEBUG" in l)]
for l in lines[-25:]:
    print("[lg]", l[:220])