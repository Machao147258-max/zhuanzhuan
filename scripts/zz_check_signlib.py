# -*- coding: utf-8 -*-
"""Check libsignLib.so presence + SignInterceptor.intercept body (line ~43)."""
import io, sys, os, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
root = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\apks\zz_decode"
print("=== lib dirs ===")
for d in sorted(glob.glob(os.path.join(root, "lib", "*"))):
    print(" ", d)
print("=== signLib variants ===")
for p in glob.glob(os.path.join(root, "lib", "**", "*sign*"), recursive=True):
    print(" ", p, os.path.getsize(p))
# SignInterceptor intercept body
p = os.path.join(root, "smali_classes6", "com", "wuba", "zhuanzhuan", "framework", "network", "interceptor", "SignInterceptor.smali")
txt = open(p, encoding="utf-8", errors="replace").read()
i = txt.find("intercept")
print("\n=== intercept method context ===")
seg = txt[i-200:i+3000]
print(seg[:3000])