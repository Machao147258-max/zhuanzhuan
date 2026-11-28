# -*- coding: utf-8 -*-
"""Find how frida_tools CLI handles .mjs (ESM) loading; check node & python versions."""
import io, sys, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import frida_tools, os.path as P
d = os.path.dirname(frida_tools.__file__)
print("[frida_tools dir]", d)
for root, dirs, files in os.walk(d):
    for f in files:
        if f.endswith(".py"):
            p = os.path.join(root, f)
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            if "mjs" in txt or "create_script" in txt or "module" in txt.lower():
                print("---", p)
                for i, line in enumerate(txt.splitlines()):
                    if ("mjs" in line or "create_script" in line or "runtime" in line and "module" in line.lower()) :
                        print(f"  {i}: {line.strip()[:150]}")