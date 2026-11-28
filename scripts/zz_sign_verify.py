# -*- coding: utf-8 -*-
"""Extract all getSign Pair results, verify MD5(params) hypothesis."""
import io, sys, os, re, hashlib, urllib.parse, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = W + r"\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

pairs = []  # (sign, paramstr_urlencoded)
for i, l in enumerate(lines):
    if "SignUtil.getSign ===" in l and "args:" in l:
        # next 12 lines for Result
        sign, ps = None, None
        for j in range(i+1, min(i+14, len(lines))):
            m = re.search(r'Result:\s*Pair\{([0-9a-f]{32})\s+(\S+)\}', lines[j])
            if m:
                sign, ps = m.group(1), m.group(2)
                break
        if sign:
            pairs.append((sign, ps))

print("[pairs]", len(pairs))
ok = 0
for sign, ps in pairs:
    # candidate raw strings: urlencoded as-is, urldecoded, and decoded
    cands = [ps, urllib.parse.unquote(ps)]
    hit = False
    for c in cands:
        if hashlib.md5(c.encode()).hexdigest() == sign:
            ok += 1
            hit = True
            break
    if not hit:
        print("[MISS]", sign, ps[:120])

print("[md5 verified]", ok, "/", len(pairs))
if len(pairs) > 4:
    print("\n=== first 5 pairs ===")
    for sign, ps in pairs[:5]:
        print("  sign=", sign)
        print("  str =", urllib.parse.unquote(ps)[:300])