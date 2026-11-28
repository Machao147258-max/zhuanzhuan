# -*- coding: utf-8 -*-
"""Grep captured log for SplashActivity/checkLogin/Cursor/FAILED + getString unique keys."""
import io, sys, re, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
P = r"dynharvest/utp_v4_captured.txt"
with open(P, "r", encoding="utf-8", errors="replace") as f:
    lines = f.readlines()
print("[total lines]", len(lines))

pats = ["SplashActivity", "checkLogin", "FAILED", "Cursor", "getColumnNames", "moveToNext", "getCount", "EditorImpl.putString"]
hits = collections.Counter()
for l in lines:
    for p in pats:
        if p in l:
            hits[p] += 1
print("[hits]", dict(hits))

print("\n==== FAILED lines ====")
for l in lines:
    if "FAILED" in l:
        print(l.rstrip()[:200])
print("\n==== SplashActivity/checkLogin lines ====")
for l in lines:
    if "SplashActivity" in l or "checkLogin" in l:
        print(l.rstrip()[:300])
print("\n==== Cursor lines ====")
for l in lines:
    if "Cursor" in l or "getColumnNames" in l or "moveToNext" in l or "getCount" in l:
        print(l.rstrip()[:250])

# getString unique key/value map (Result lines)
print("\n==== getString unique KV ====")
kv = collections.OrderedDict()
i = 0
while i < len(lines):
    m = re.match(r".*=== (\S+?)\.(\w+) ===(?: \| args: \[(.*?)\])?$", lines[i].rstrip())
    if m and m.group(2) == "getString":
        args = m.group(3).split(", ") if m.group(3) else []
        key = args[0] if len(args) > 0 else "?"
        # find next Result line
        val = "?"
        for j in range(i+1, min(i+10, len(lines))):
            rm = re.match(r".*Result: (.*)$", lines[j].rstrip())
            if rm:
                val = rm.group(1)
                break
        kv.setdefault(key, val)
    i += 1
for k, v in kv.items():
    print(f"{k} => {v[:200]}")