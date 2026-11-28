# -*- coding: utf-8 -*-
"""frida CLI quiet mode: spawn zhuanzhuan with ESM agent, run 80s, capture output."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
os.chdir(W)
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(a, t=30):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"

adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)
adb(["shell", "am", "force-stop", "com.wuba.zhuanzhuan"], t=15)
time.sleep(1)

cmd = ["frida", "-H", "127.0.0.1:27042", "-f", "com.wuba.zhuanzhuan",
       "-l", "zz_agent.mjs", "--runtime=v8", "-q", "-t", "80", "-o", "dynharvest/zz_frida_cli_out.txt"]
print("[cmd]", " ".join(cmd[:6]), "...")
r = subprocess.run(cmd, capture_output=True, timeout=140)
print("[rc]", r.returncode)
if r.stdout:
    print("[stdout]", r.stdout.decode("utf-8", "replace")[:500])
if r.stderr:
    print("[stderr]", r.stderr.decode("utf-8", "replace")[:500])