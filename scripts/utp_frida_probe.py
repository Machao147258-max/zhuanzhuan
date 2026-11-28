# -*- coding: utf-8 -*-
"""Probe frida deployment status: device frida-server, windows frida tooling."""
import subprocess, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(a, t=45):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"

adb(["connect", "127.0.0.1:16416"])
rc, out, err = adb(["shell", "ls", "-l", "/data/local/tmp/frida-server*"], t=30)
print("[device frida-server]", rc, out.strip(), err.strip()[:120])
rc, out, err = adb(["shell", "getprop", "ro.product.cpu.abi"])
print("[abi]", out.strip())
rc, out, err = adb(["shell", "ls", "-l", "/data/local/tmp/"], t=30)
print("[tmp files]\n", out)

print("\n[windows frida]")
for c in [["frida-ps", "--version"], ["frida", "--version"], ["python", "-m", "frida", "--version"]]:
    try:
        r = subprocess.run(c, capture_output=True, timeout=30)
        print(c, "rc=", r.returncode, (r.stdout or r.stderr).decode("utf-8", "replace").strip()[:120])
    except Exception as e:
        print(c, "err", e)

# check frida python module
try:
    import frida
    print("[py frida]", frida.__version__)
except Exception as e:
    print("[py frida] NOT installed:", e)