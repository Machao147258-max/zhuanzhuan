# -*- coding: utf-8 -*-
"""Verify sign algorithm: try MD5 variants on each (sign, paramstring) pair."""
import io, sys, os, re, hashlib, urllib.parse, json, itertools
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = W + r"\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

pairs = []
for l in lines:
    m = re.search(r'Result:\s*Pair\{([0-9a-f]{32})\s+(.+?)\}$', l.strip())
    if m:
        pairs.append((m.group(1), m.group(2)))
print("[pairs]", len(pairs))

salts = ["", "zhuazhuan", "zhuanzhuan", "zz", "zzapp", "mtd6888", "58", "58tongcheng",
         "zhuazhuanAPP", "lego", "Lego", "zzReqT", "zhuazhua", "ps58", "xiaoqu",
         "coke", "wuba", "sxR5", "8588", "zhuanzhuan2015", "zz@2015", "zhuanzhuan@58",
         "neo", "NEO", "neo58", "NEO58", "mtd", "MTD"]

def variants(ps):
    """return candidate raw signing strings"""
    out = set()
    decoded = urllib.parse.unquote(ps)
    out.add(ps)
    out.add(decoded)
    # maybe params joined with & originally
    if "&" in decoded:
        out.add(decoded)
    # maybe trailing & or =
    out.add(decoded + "&")
    out.add(ps + "&")
    # key=value pairs without separator: try adding & between (key=value)(key=value) impossible reliably
    return list(out)

found = []
for sign, ps in pairs:
    for cand in variants(ps):
        for salt in salts:
            for core in (cand, cand + salt, salt + cand, cand + "&" + salt, salt + "&" + cand, cand + "&key=" + salt):
                if hashlib.md5(core.encode()).hexdigest() == sign:
                    found.append((sign, ps, core))
                    break
            else:
                continue
            break
        else:
            continue
        break

print("[found]", len(found))
for s, ps, core in found[:10]:
    print("  sign=", s)
    print("  ps  =", urllib.parse.unquote(ps)[:160])
    print("  core=", core[:200])

# dump pairs to json for record
outd = [{"sign": s, "params": urllib.parse.unquote(p)[:2000]} for s, p in pairs]
json.dump(outd, open(os.path.join(W, "dynharvest", "zz_sign_pairs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("[saved zz_sign_pairs.json]", len(outd))