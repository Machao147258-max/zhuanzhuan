# -*- coding: utf-8 -*-
"""Locate frida python package & java-bridge files; test ESM import approach on systemui."""
import subprocess, io, sys, time, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
import frida
print("[frida py]", frida.__version__, frida.__file__)

base = os.path.dirname(frida.__file__)
print("[pkg dir]", base)
for p in glob.glob(base + "/**/*.js", recursive=True)[:40]:
    print("  ", p)
for p in glob.glob(base + "/**/*frida-java*", recursive=True)[:20]:
    print("  J:", p)
# frida core resources
try:
    from frida import _frida
    print("[core]", _frida.__file__)
except Exception as e:
    print("[core err]", e)
# check bundled core for java bridge resource
core_dir = os.path.join(base, "core")
if os.path.isdir(core_dir):
    for p in glob.glob(core_dir + "/**/*", recursive=True)[:40]:
        print("  C:", p)