# -*- coding: utf-8 -*-
"""Full diag: fresh start zz, trivial attach, process liveness, logcat."""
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
adb(["shell", "am", "force-stop", "com.wuba.zhuanzhuan"], t=15)
time.sleep(1)
adb(["shell", "logcat", "-c"], t=15)
rc, out, err = adb(["shell", "monkey", "-p", "com.wuba.zhuanzhuan", "-c", "android.intent.category.LAUNCHER", "1"], t=30)
print("[monkey]", out.strip()[-160:])
time.sleep(10)
rc, out, err = adb(["shell", "pidof", "com.wuba.zhuanzhuan"], t=15)
pids = out.strip().split()
print("[zz pids after 10s]", pids)
if not pids:
    rc, out, err = adb(["shell", "dumpsys", "activity", "activities", "|", "grep", "-i", "zhuanzhuan"], t=25)
    print("[dumpsys]", out.strip()[:400])
    rc, out, err = adb(["shell", "logcat", "-d", "-t", "100"], t=25)
    for l in out.splitlines():
        if "zhuanzhuan" in l or "FATAL" in l or "SIGSEGV" in l:
            print("[lg]", l[:200])
    sys.exit(0)
pid = pids[0]

open(os.path.join(W, "trivial.js"), "w", encoding="utf-8").write("console.log('[t] trivial loaded pid=' + Process.id);")
cmd = ["frida", "-H", "127.0.0.1:27042", "-p", pid, "-l", "trivial.js", "-q", "-o", os.path.join(W, "dynharvest/zz_attach_trivial.txt")]
r = subprocess.run(cmd, capture_output=True, timeout=45)
print("[trivial attach] rc", r.returncode)
try:
    print("[file]", open(os.path.join(W, "dynharvest/zz_attach_trivial.txt"), encoding="utf-8", errors="replace").read()[:800])
except Exception as e:
    print("[nofile]", e)
time.sleep(1)
rc, out, err = adb(["shell", "pidof", "com.wuba.zhuanzhuan"], t=15)
print("[zz pids after trivial attach]", out.strip().split())
rc, out, err = adb(["shell", "logcat", "-d", "-t", "300"], t=25)
for l in out.splitlines():
    if "zhuanzhuan" in l or "FATAL" in l or "SIGSEGV" in l or "LLKM" in l or "tombstone" in l.lower():
        print("[lg]", l[:220])