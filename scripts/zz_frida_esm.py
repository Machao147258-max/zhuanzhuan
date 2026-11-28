# -*- coding: utf-8 -*-
"""frida 17: ESM (.mjs) + import frida-java-bridge on systemui."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import frida
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
def adb(a, t=30):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"
adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)
rc, out, err = adb(["shell", "pidof", "com.android.systemui"])
pid = int(out.strip().split()[0])
dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)

js_esm = """
import Java from 'frida-java-bridge';
Java.perform(function () {
  send("ESM-OK pid=" + Process.id + " proc=" + Java.use("android.app.ActivityThread").currentActivityThread().getProcessName());
});
"""
for name in ["agent.mjs"]:
    try:
        s = session.create_script(js_esm, name=name, runtime="v8")
        got = []
        s.on("message", lambda m, d: got.append(m))
        s.load()
        time.sleep(2)
        print(f"[esm {name}] {got}")
        s.unload()
    except Exception as e:
        print(f"[esm {name}] ERR {str(e)[:300]}")
try:
    session.detach()
except Exception:
    pass