# -*- coding: utf-8 -*-
"""Find SignUtil smali files + getSign callers across zz_decode."""
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
root = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\apks\zz_decode"
# 1. locate SignUtil*.smali
print("=== SignUtil files ===")
for dirpath, dirs, files in os.walk(root):
    for f in files:
        if f.endswith(".smali") and "SignUtil" in f:
            print(os.path.join(dirpath, f))
# 2. files referencing SignUtil->getSign
print("\n=== callers of SignUtil.getSign (sample) ===")
hits = 0
for dirpath, dirs, files in os.walk(root):
    if hits > 12: break
    for f in files:
        if not f.endswith(".smali"): continue
        p = os.path.join(dirpath, f)
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                txt = fh.read()
        except Exception:
            continue
        if "SignUtil;->getSign" in txt:
            print(p)
            hits += 1
print("\n[total caller files]", hits)