# -*- coding: utf-8 -*-
"""Show raw hook-call line format in captured log"""
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = os.path.join(W, "dynharvest", "utp_captured.txt")
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
print("=== lines containing '===' (first 30) ===")
c = 0
for l in lines:
    if "===" in l:
        print(repr(l[:250]))
        c += 1
        if c >= 30:
            break
print("count of '===' lines:", sum(1 for l in lines if "===" in l))
# show first 40 lines of file to understand structure
print("\n=== first 40 lines ===")
for l in lines[:40]:
    print(repr(l[:200]))