# -*- coding: utf-8 -*-
"""Deterministic Java-bridge loading test on systemui via Python API + v8."""
import subprocess, io, sys, time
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

variants = {
    "A_req": "const { default: Java } = require('frida-java-bridge'); Java.perform(function(){ send('OKA '+Process.id); });",
    "B_esm_mjs": "import Java from 'frida-java-bridge'; Java.perform(function(){ send('OKB '+Process.id); });",
    "C_glob": "send('typeof Java=' + (typeof Java) + ' req=' + (typeof require));",
}
for k, js in variants.items():
    for name in (["agent.mjs"] if k == "B_esm_mjs" else ["agent.js"]):
        try:
            s = session.create_script(js, name=name, runtime="v8")
            got = []
            s.on("message", lambda m, d, _g=got: _g.append(m))
            s.load()
            time.sleep(1.2)
            print(f"[{k} name={name}] {got}")
            s.unload()
        except Exception as e:
            print(f"[{k} name={name}] ERR {str(e)[:300]}")
try:
    session.detach()
except Exception:
    pass