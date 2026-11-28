# -*- coding: utf-8 -*-
"""Attach-mode zhuanzhuan analysis: am start -> wait -> frida attach (-p) -> collect 90s."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
def adb(a, t=60):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"

adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)
# restart app fresh
adb(["shell", "am", "force-stop", "com.wuba.zhuanzhuan"], t=20)
time.sleep(1)
rc, out, err = adb(["shell", "monkey", "-p", "com.wuba.zhuanzhuan", "-c", "android.intent.category.LAUNCHER", "1"], t=30)
print("[monkey rc]", rc, out.strip()[-200:])
print("[warmup 9s]")
time.sleep(9)
rc, out, err = adb(["shell", "pidof", "com.wuba.zhuanzhuan"], t=15)
pids = out.strip().split()
print("[zz pids]", pids)
if not pids:
    print("[NO PID - app not running]")
    sys.exit(1)
pid = pids[0]

cmd = ["frida", "-H", "127.0.0.1:27042", "-p", pid, "-l", "zz_agent_cjs.js", "-q", "-t", "85", "-o", "dynharvest/zz_attach_out.txt"]
print("[cmd]", " ".join(cmd[:5]), "...")
r = subprocess.run(cmd, capture_output=True, timeout=150)
print("[rc]", r.returncode)
if r.stderr:
    print("[stderr]", r.stderr.decode("utf-8", "replace")[:800])
try:
    outtxt = open("dynharvest/zz_attach_out.txt", encoding="utf-8", errors="replace").read()
    print("[out len]", len(outtxt))
    print(outtxt[:3000])
except FileNotFoundError:
    print("[no output file]")