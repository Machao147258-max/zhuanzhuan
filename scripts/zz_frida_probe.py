# -*- coding: utf-8 -*-
"""Probe frida runtime: Java bridge availability, frida version, minimal script."""
import subprocess, io, sys, time, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import frida

print("[frida py]", frida.__version__)

r = subprocess.run(["frida", "--version"], capture_output=True, timeout=30)
print("[frida cli]", (r.stdout or r.stderr).decode("utf-8", "replace").strip())

W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(a, t=30):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception:
        return -1, "", "exc"

adb(["connect", "127.0.0.1:16416"])
adb(["forward", "tcp:27042", "tcp:27042"], t=15)

# test attach to a running Java process: use com.android.systemui (always alive)
rc, out, err = adb(["shell", "pidof", "com.android.systemui"])
print("[systemui pid]", out.strip())
pid = int(out.strip().split()[0])

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)

test_js = """
(function () {
  send("TYPEOF Java=" + (typeof Java));
  send("TYPEOF require=" + (typeof require));
  try {
    Java.perform(function () {
      send("JAVA-PERFORM OK, framework=" + Java.use("android.app.ActivityThread").currentActivityThread().getProcessName());
    });
  } catch (e) {
    send("JAVA-PERFORM ERR " + e);
  }
})();
"""
for runtime in ["qjs", "v8"]:
    try:
        s = session.create_script(test_js, runtime=runtime)
        got = []
        s.on("message", lambda m, d: got.append(m))
        s.load()
        time.sleep(1)
        print(f"[runtime={runtime}] {got}")
        s.unload()
    except Exception as e:
        print(f"[runtime={runtime}] load err: {e}")

try:
    session.detach()
except Exception:
    pass