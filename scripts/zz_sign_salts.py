# -*- coding: utf-8 -*-
"""Retry MD5 with real salts from libsignLib.so strings on all sign pairs."""
import io, sys, os, re, hashlib, urllib.parse, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
pairs = json.load(open(W + r"\dynharvest\zz_sign_pairs.json", encoding="utf-8"))
print("[pairs]", len(pairs))
salts = ["57245B122E927B9DDD4B01CD67B9202B96C3ABED", "smiletozz",
         "57245B122E927B9DDD4B01CD67B9202B96C3ABED82", "smiletozz57245B122E927B9DDD4B01CD67B9202B96C3ABED",
         "com.wuba.zhuanzhuan", "com.wuba.zhuanzhuan57245B122E927B9DDD4B01CD67B9202B96C3ABED"]

def md5(s):
    return hashlib.md5(s.encode()).hexdigest()

def gen_candidates(ps):
    """param string variants"""
    d = urllib.parse.unquote(ps)
    out = set()
    for base in (ps, d, d.replace("%3D", "=").replace("%26", "&"), ps.replace("%26", "&")):
        out.add(base)
        # key=value joined without separator might need & between: try "a=b&c=d" if "&" present
    # also try removing trailing '=' (empty zztk=)
    out.add(d.rstrip("="))
    return out

found = []
tested = 0
for pair in pairs:
    sign, ps = pair["sign"], pair["params"]
    # params stored already unquoted in json? we stored urllib.parse.unquote(p). Check format
    for c in gen_candidates(ps):
        for salt in salts:
            for core in (c + salt, salt + c, c + "&" + salt, salt + "&" + c,
                         c + salt.lower(), salt.lower() + c,
                         c + "&key=" + salt, c + "key=" + salt, c + "|" + salt, salt + "|" + c):
                tested += 1
                if md5(core) == sign:
                    found.append((sign, c, core))
                    break
            else:
                continue
            break
        else:
            continue
        break
print("[tested combos]", tested)
print("[found]", len(found))
for s, c, core in found[:10]:
    print("  sign=", s)
    print("  cand=", c[:160])
    print("  core=", core[:200])
if not found:
    # print first pair for manual analysis
    print("[sample first pair]", json.dumps(pairs[0], ensure_ascii=False)[:400])