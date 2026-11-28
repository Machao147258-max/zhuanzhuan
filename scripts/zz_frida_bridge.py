# -*- coding: utf-8 -*-
"""Test frida 17 Java bridge loading approaches on systemui (always-alive java process)."""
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
print("[systemui pid]", pid)

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)

tests = {
    "import-bridge": """
import Java from 'frida-java-bridge';
Java.perform(function () {
  send("OK import-bridge: " + Java.use("android.app.ActivityThread").currentActivityThread().getProcessName());
});
""",
    "global-require": """
const { default: Java } = require('frida-java-bridge');
Java.perform(function () {
  send("OK global-require: " + Java.use("android.app.ActivityThread").currentActivityThread().getProcessName());
});
""",
}

for name, js in tests.items():
    for runtime in ["v8", "qjs"]:
        try:
            s = session.create_script(js, runtime=runtime)
            got = []
            def onmsg(m, d, _g=got):
                _g.append(m)
            s.on("message", onmsg)
            s.load()
            time.sleep(1.5)
            print(f"[{name} / {runtime}] -> {got}")
            s.unload()
        except Exception as e:
            print(f"[{name} / {runtime}] ERR {str(e)[:200]}")
try:
    session.detach()
except Exception:
    pass