# -*- coding: utf-8 -*-
"""Exact verification of getSign algorithm derived from disassembly:
    out[k] = params_utf8[2k % lenP] ^ deviceId_utf8[(2k+1) % lenD]  for k in 0..lenP-1
    buf = out + b"smiletozz"
    sig = hashlib.md5(buf).hexdigest()
Try candidate deviceId values and URL-encode variants against 9 real pairs.
"""
import io, sys, hashlib, urllib.parse, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

PAIRS = [
    ("zzReqT=1793365109877zztk=", "3b5e899e503452ccdfead2ea3dd3e506"),
    ("a=z9HPb=z9HPtimestamp=1793365110563zzReqT=1793365110574zztk=", "2638fb33644eec8d466e89c8e6b5ab5d"),
    ("retry=0scene=foregroundtrackv=1zzReqT=1793365111092zztk=", "c002d7620c19e35683a6d81ceb7d3924"),
    ("zzReqT=1793365111132zztk=", "9b4bb813a7c0b92a20dc8c9037306db6"),
    ("certVersion=20260319zzReqT=1793365112807zztk=", "c5c631f02417531c930634d3f56d1707"),
    ("capacity=135192317952zzReqT=1793365114896zztk=", "6978871bd19b37f74545d1b52a01c25b"),
    ("configversion=12.18.5zzReqT=1793365114978zztk=", "1a819ff7471ddad70b262f8dfb200958"),
    ("pageId=I1071type=0zzReqT=1793365115751zztk=", "ee5ced51a3e58e6bd321fb9dcd192784"),
    ("scene=homePagezzReqT=1793365114979zztk=", "10b9cc5411512e656d891dcc50d44bb9"),
]

DEV_CANDS = [
    "1796753381",                    # prefs deviceId
    "MTc5Njc1MzM4MQ==",              # base64 of deviceId
    "ce2e69d0-72c0-44e7-b81c-17c3d3a6a463",  # androidIdBugWorkAround
    "DUIHbb1ARwLjnM8yUmoKcc895KwduP1K32g6",  # fdevid
    "2.17.4.20",                     # agentVersion
    "8EDB92C1DF3844AA8CAC82FF729C2664",  # userId
    "02:00:00:00:00:00",             # mac
    "XSz5YSjX/BGmHnxkkpadgRzOCUZY2ejYRR4OH5mK7wxV+eGkQaaYxdTPR38=",  # androidIdX
    "179675338102:00:00:00:00:00",   # deviceId+mac
    "8EDB92C1DF3844AA8CAC82FF729C26641796753381",
    "MTc5Njc1MzM4MQ",                # base64 without padding
]

def sign(params: bytes, dev: bytes):
    n = len(params)
    out = bytearray(n)
    for k in range(n):
        out[k] = params[(2*k) % n] ^ dev[(2*k+1) % len(dev)] if len(dev) else params[(2*k) % n]
    return hashlib.md5(bytes(out) + b"smiletozz").hexdigest()

def sign_rev(params: bytes, dev: bytes):
    n = len(params)
    out = bytearray(n)
    for k in range(n):
        out[k] = dev[(2*k) % len(dev)] ^ params[(2*k+1) % n] if len(dev) else params[(2*k) % n]
    return hashlib.md5(bytes(out) + b"smiletozz").hexdigest()

def sign_nosalt(params: bytes, dev: bytes):
    n = len(params)
    out = bytearray(n)
    for k in range(n):
        out[k] = params[(2*k) % n] ^ dev[(2*k+1) % len(dev)] if len(dev) else params[(2*k) % n]
    return hashlib.md5(bytes(out)).hexdigest()

best = []
for di, dev in enumerate(DEV_CANDS):
    for params_mode in ("raw", "quote", "quote_plus"):
        for fn_name, fn in (("fwd", sign), ("rev", sign_rev), ("nosalt", sign_nosalt)):
            hits, miss = 0, []
            for p, expect in PAIRS:
                pp = p.encode()
                if params_mode == "quote":
                    pp = urllib.parse.quote(p).encode()
                elif params_mode == "quote_plus":
                    pp = urllib.parse.quote_plus(p).encode()
                got = fn(pp, dev.encode())
                if got == expect:
                    hits += 1
                else:
                    miss.append((p[:24], expect, got))
            if hits:
                best.append((hits, di, dev, params_mode, fn_name, miss))
                print("HIT %d/9  dev=%r mode=%s fn=%s" % (hits, dev, params_mode, fn_name))
                for m in miss[:3]:
                    print("   miss p=%r exp=%s got=%s" % m)
print("== summary: %d candidate combos with >=1 hit ==" % len(best))
if not best:
    print("NO HIT with these candidates")