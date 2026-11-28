# -*- coding: utf-8 -*-
"""Search signlib strings for keys/salts/algorithm constants + readable strings >=6 chars."""
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
txt = open(W + r"\dynharvest\signlib_strings.txt", encoding="utf-8", errors="replace").read()
lines = txt.replace("\r", "").split("\n")
# readable: len>=6, mostly printable, not _ZT (mangled)
read = []
for l in lines:
    s = l.strip()
    if len(s) < 6:
        continue
    if s.startswith("_ZT"):
        continue
    if not re.match(r'^[\x20-\x7e]+$', s):
        continue
    # filter pure mangled-ish
    read.append(s)
print("[readable]", len(read))
for s in read:
    print("  ", s[:160])

print("\n=== keyword hits ===")
kws = ["salt", "key", "Key", "SECRET", "secret", "sign", "Sign", "md5", "MD5", "sha", "SHA", "hex", "Hex", "dev", "Dev", "serial", "app_", "zc_", "fs_"]
for s in read:
    if any(k in s for k in kws):
        print("  *", s[:180])