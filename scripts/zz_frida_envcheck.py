# -*- coding: utf-8 -*-
"""Check device frida binaries + frida-compile feasibility."""
import subprocess, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
def adb(a, t=30):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
for line in ["ls -la /data/local/tmp/", "ls -la /data/local/tmp/*frida* 2>/dev/null"]:
    rc, out, err = adb(["shell", line], t=20)
    print(f"### {line}\n{out}\n{err}")
# versions probe
for b in ["frida-server-1711", "frida-server-16", "frida-server", "nosuke-server-v3", "fs17x86"]:
    rc, out, err = adb(["shell", f"{b} --version 2>/dev/null || echo N/A"], t=15)
    print(f"[{b}] {out.strip()[:80]}")
# frida-compile help
rc, out, err = subprocess.run(["frida-compile", "--help"], capture_output=True, timeout=60)
print("[frida-compile help]\n", (out or err).decode("utf-8", "replace")[:1200])
# node availability
rc, out = subprocess.run(["node", "--version"], capture_output=True, timeout=30)
print("[node]", (out or b"").decode("utf-8", "replace").strip() or "NONE")