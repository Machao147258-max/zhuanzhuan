# -*- coding: utf-8 -*-
"""Start frida-server-1711 (x86_64, matches windows 17.11.0) and test connectivity."""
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
# kill any running frida servers to avoid port conflict
adb(["shell", "pkill", "-f", "frida-server"], t=20)
adb(["shell", "pkill", "-f", "nosuke-server"], t=20)
time.sleep(1)
# start frida-server-1711 in background via nohup
rc, out, err = adb(["shell", "nohup", "/data/local/tmp/frida-server-1711", "-l", "0.0.0.0:27042", ">", "/data/local/tmp/fs1711_new.log", "2>&1", "&"], t=15)
print("[start]", rc, err.strip()[:100])
time.sleep(3)
# verify listening
rc, out, err = adb(["shell", "ps", "-A", "|", "grep", "frida"], t=20)
print("[ps frida]\n", out)
rc, out, err = adb(["shell", "cat", "/data/local/tmp/fs1711_new.log"], t=15)
print("[log]\n", out[:500])