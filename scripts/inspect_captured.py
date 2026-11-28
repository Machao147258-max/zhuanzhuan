# -*- coding: utf-8 -*-
"""Inspect exact Result line format in captured log + process maps + device sqlite3 test"""
import subprocess, io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"

def adb(a, t=60):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + a, capture_output=True, timeout=t)
        return r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception as e:
        return "", str(e)

# 1. inspect Result line format in captured
p = os.path.join(W, "dynharvest", "utp_captured.txt")
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
print("=== sample lines containing 'Result:' ===")
c = 0
for l in lines:
    if "Result:" in l:
        print(repr(l[:220]))
        c += 1
        if c >= 12:
            break
print("... total lines with 'Result:' =", sum(1 for l in lines if "Result:" in l))

# also check what hooks appear (=== patterns)
print("\n=== hook call patterns ===")
from collections import Counter
hookc = Counter()
for l in lines:
    m = re.search(r"=== (\S+?)#(\w+) === \| args:", l)
    if m:
        hookc[m.group(1) + "#" + m.group(2)] += 1
for k, v in hookc.most_common(40):
    print(v, k)