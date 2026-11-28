# -*- coding: utf-8 -*-
"""Raw look at getSign + getString log rows (full context) and result placement."""
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

# show every row mentioning getSign (up to 30), full line
print("=== getSign rows (full) ===")
c = 0
for i, l in enumerate(lines):
    if "getSign" in l:
        print(f"[{i}]", l.strip()[:600])
        c += 1
        if c >= 24: break

print("\n=== one getString row with neighbour lines (first 8) ===")
c = 0
for i, l in enumerate(lines):
    if "SharedPreferencesImpl.getString" in l:
        for j in range(max(0, i-1), min(len(lines), i+3)):
            print(f"[{j}]", lines[j].strip()[:300])
        c += 1
        if c >= 6: break

print("\n=== one rawQuery row with neighbour (first 5) ===")
c = 0
for i, l in enumerate(lines):
    if "rawQuery" in l:
        for j in range(max(0, i-1), min(len(lines), i+3)):
            print(f"[{j}]", lines[j].strip()[:300])
        c += 1
        if c >= 5: break