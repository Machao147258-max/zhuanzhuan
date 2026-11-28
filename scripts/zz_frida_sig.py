# -*- coding: utf-8 -*-
"""Introspect create_script signature & check frida-compile availability."""
import io, sys, inspect, shutil, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import frida
dev_mgr = frida.get_device_manager()
d = dev_mgr.add_remote_device("127.0.0.1:27042")
print("[create_script sig]", inspect.signature(d.attach if False else d.__class__))
# get session type without attaching: create a dummy
import time
try:
    s = d.attach("com.android.systemui")
    print("[session.create_script sig]", inspect.signature(s.create_script))
    print("[session.create_script doc]\n", (s.create_script.__doc__ or "")[:2000])
    s.detach()
except Exception as e:
    print("attach err", e)

print("[frida-compile]", shutil.which("frida-compile"))
print("[frida-trace]", shutil.which("frida-trace"))
r = subprocess.run(["pip", "show", "frida-tools"], capture_output=True, timeout=60)
print((r.stdout or b"").decode("utf-8", "replace")[:800])