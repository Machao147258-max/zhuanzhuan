# -*- coding: utf-8 -*-
"""Global extract all Result: Pair{...} lines + all getSign rows with full context."""
import io, sys, os, re, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = W + r"\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

print("=== ALL Pair{ lines ===")
pl = [l for l in lines if "Pair{" in l]
print("[count]", len(pl))
for l in pl[:20]:
    print("  ", l.strip()[:400])

print("\n=== getSign rows w/ stack - raw (all 39) ===")
gs = [l for l in lines if "SignUtil.getSign" in l]
print("[getSign rows]", len(gs))
for l in gs:
    print("  ", l.strip()[:300])