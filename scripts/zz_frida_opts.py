# -*- coding: utf-8 -*-
"""Inspect frida 17 create_script signature/doc + try variants."""
import io, sys, inspect
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import frida
print("[ver]", frida.__version__)

# print create_script doc
try:
    import frida.core as core
    print("[create_script doc]\n", core.Script.__doc__ if hasattr(core, "Script") else "no core.Script")
except Exception as e:
    print("core err", e)

# inspect Device.create_script options via session
dev_mgr = frida.get_device_manager()
d = dev_mgr.add_remote_device("127.0.0.1:27042")
sess = d.attach("com.android.systemui") if False else None

src = "send('hi');"
# try various runtime+name+flags
import subprocess, os, time
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
subprocess.run([ADB, "-s", "127.0.0.1:16416", "connect"], capture_output=True, timeout=15)
subprocess.run([ADB, "-s", "127.0.0.1:16416", "forward", "tcp:27042", "tcp:27042"], capture_output=True, timeout=15)

r = subprocess.run([ADB, "-s", "127.0.0.1:16416", "shell", "pidof", "com.android.systemui"], capture_output=True, timeout=20)
pid = int(r.stdout.decode().strip().split()[0])
sess = d.attach(pid)
print("[attached]", pid)

variants = [
    {"runtime": "v8", "name": "agent.mjs"},
    {"runtime": "v8", "name": "agent.js", "format": "esm"},
    {"runtime": "v8"},
]
js = "send('plain-ok');"
for kw in variants:
    try:
        s = sess.create_script(js, **kw)
        got = []
        s.on("message", lambda m, dd: got.append(m))
        s.load()
        time.sleep(0.8)
        print(f"[{kw}] -> {got}")
        s.unload()
    except Exception as e:
        print(f"[{kw}] ERR {str(e)[:200]}")
try:
    sess.detach()
except Exception:
    pass