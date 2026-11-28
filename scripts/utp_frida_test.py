# -*- coding: utf-8 -*-
"""Test frida connectivity: adb forward + frida-ps."""
import subprocess, io, sys, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(a, t=45):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"

adb(["connect", "127.0.0.1:16416"])
# setup port forward 27042
rc, out, err = adb(["forward", "tcp:27042", "tcp:27042"], t=15)
print("[forward]", rc, err.strip()[:100])
time.sleep(1)

for cmd in [["frida-ps", "-H", "127.0.0.1:27042"], ["frida-ps", "-U"]]:
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=40)
        o = (r.stdout or b"").decode("utf-8", "replace")
        e = (r.stderr or b"").decode("utf-8", "replace")
        print(f"\n[{' '.join(cmd)}] rc={r.returncode}")
        print(o[:800])
        if e.strip():
            print("[stderr]", e[:300])
    except Exception as ex:
        print(cmd, "err", ex)