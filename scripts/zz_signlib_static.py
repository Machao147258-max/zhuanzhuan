# -*- coding: utf-8 -*-
"""Locate libsignLib.so in decode tree; dump exported JNI symbols + key strings."""
import io, sys, os, re, glob, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
root = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\apks\zz_decode\lib"
for p in glob.glob(os.path.join(root, "**", "*sign*"), recursive=True):
    print("FOUND", p, os.path.getsize(p))

# pick arm64 or x86_64 (emu arch)
cands = glob.glob(os.path.join(root, "**", "libsignLib.so"), recursive=True)
print(cands)
so = None
for c in cands:
    if "arm64" in c or "x86_64" in c:
        so = c
if so is None and cands:
    so = cands[0]
print("[choose]", so)

out = os.path.join(r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\dynharvest", "signlib_strings.txt")
r = subprocess.run(["strings", "-n", "5", so], capture_output=True, text=True, errors="replace", timeout=60)
open(out, "w", encoding="utf-8", errors="replace").write(r.stdout)
print("[strings]", len(r.stdout.splitlines()))
# JNI exports
r2 = subprocess.run(["objdump", "-T", so], capture_output=True, text=True, errors="replace", timeout=60)
print("=== exported (Java_) ===")
for l in r2.stdout.splitlines():
    if "Java_" in l:
        print("  ", l.strip())