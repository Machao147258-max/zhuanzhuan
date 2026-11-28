# -*- coding: utf-8 -*-
"""Check zhitong process state and dump native heap strings for SQLite plaintext pages."""
import subprocess, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

def adb(a, t=120):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception as e:
        return "", str(e)

o, e = adb(["connect", "127.0.0.1:16416"])
print("[connect]", o.strip())

o, e = adb(["shell", "pidof", "net.unitepower.zhitong"])
print("[pidof]", o.strip())
pids = o.strip().split()
for pid in pids:
    o2, _ = adb(["shell", "cat", "/proc/%s/status" % pid])
    for l in o2.splitlines():
        if l.startswith(("Name:", "State:", "Uid:")):
            print("pid", pid, l.strip())
    o3, _ = adb(["shell", "cat", "/proc/%s/maps" % pid])
    # find anon heap large regions
    anon = []
    for l in o3.splitlines():
        parts = l.split()
        if len(parts) < 6:
            continue
        if parts[5] in ("[heap]", ""):
            try:
                rng = parts[0].split("-")
                sz = int(rng[1], 16) - int(rng[0], 16)
                if sz > 1024 * 1024:
                    anon.append((rng[0], rng[1], sz, parts[5]))
            except Exception:
                pass
    print("pid", pid, "big anon regions:", anon[:8])

# try dumpheap native for the first (main) pid
if pids:
    mainpid = pids[0]
    hp = "/data/local/tmp/utp_native.hprof"
    o, e = adb(["shell", "am", "dumpheap", "-n", mainpid, hp], t=180)
    print("[dumpheap]", o.strip()[:300], e.strip()[:200])
    o, e = adb(["shell", "ls", "-la", hp])
    print("[hprof]", o.strip())