# -*- coding: utf-8 -*-
"""Re-extract RAW (urlencoded) pair strings from log; brute with real salts; disasm getSign."""
import io, sys, os, re, hashlib, urllib.parse, json, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = W + r"\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
pairs = []
for l in lines:
    m = re.search(r'Result:\s*Pair\{([0-9a-f]{32})\s+(.+?)\}$', l.strip())
    if m:
        pairs.append((m.group(1), m.group(2)))  # raw urlencoded
print("[raw pairs]", len(pairs))

def md5(s): return hashlib.md5(s.encode()).hexdigest()

salts = ["57245B122E927B9DDD4B01CD67B9202B96C3ABED",
         "57245b122e927b9ddd4b01cd67b9202b96c3abed",
         "smiletozz", "com.wuba.zhuanzhuan",
         "57245B122E927B9DDD4B01CD67B9202B96C3ABEDsmiletozz",
         "smiletozz57245B122E927B9DDD4B01CD67B9202B96C3ABED",
         "57245B122E927B9DDD4B01CD67B9202B96C3ABED82"]

found = []
tested = 0
for sign, enc in pairs:
    dec = urllib.parse.unquote(enc)
    cands = set()
    for base in (enc, dec, enc + "&", dec + "&", enc.rstrip("="), dec.rstrip("=")):
        cands.add(base)
        for salt in salts:
            for core in (base + salt, salt + base, base + "&" + salt, salt + "&" + base,
                         base + "|" + salt, salt + "|" + base,
                         base + salt.lower(), salt.lower() + base):
                tested += 1
                if md5(core) == sign:
                    found.append((sign, base, core))
                    break
            else:
                continue
            break
        else:
            continue
        break
    else:
        continue
    break

print("[tested]", tested, "[found]", len(found))
for s, c, core in found[:5]:
    print("  sign=", s)
    print("  cand=", repr(c)[:150])
    print("  core=", repr(core)[:200])
if not found:
    print("[no match yet; sample]", pairs[0][0], repr(pairs[0][1][:80]))
    # also try sha1 of params
    for sign, enc in pairs[:3]:
        dec = urllib.parse.unquote(enc)
        for base in (enc, dec):
            for a in (hashlib.sha1(base.encode()).hexdigest(), hashlib.sha1(base.encode()).hexdigest().upper()):
                if a == sign:
                    print("[SHA1 HIT]", sign, repr(base))