#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""签名算法最终对拍：用真实抓取 Pair 裁决候选算法。
真实材料（zz_v5_prefs_dump.txt / zz_sign_pairs.json 同轮捕获）：
  deviceId   = "1796753381"   (prefs [deviceId] MTc5Njc1MzM4MQ==)
  versionName= "2.17.4.20"    (prefs [agentVersion] Mi4xNy40LjIw)
  userId     = "8EDB92C1DF3844AA8CAC82FF729C2664"
Pair#1: params="zzReqT=1793365109877zztk=" sign="3b5e899e503452ccdfead2ea3dd3e506"
Pair#2: params="a=z9HPb=z9HPtimestamp=1793365110563zzReqT=1793365110574zztk=" sign="2638fb33644eec8d466e89c8e6b5ab5d"
候选算法（按静态还原假设拼装）:
  V1: stream = params ^ versionName (逐字节循环) ; md5(stream + b"smiletozz")
  V2: stream[i] = params[(2i)%n] ^ device[(2i+1)%m] ; md5(stream + b"smiletozz")   [zz_sign_impl.py]
  V3: stream = params ^ deviceId 逐字节 ; md5(stream + b"smiletozz")
  V4: md5(params + salt) 等无密钥组合
"""
import hashlib, itertools, json, base64

SALT = b"smiletozz"
VER = "2.17.4.20"
DEV = "1796753381"
UID = "8EDB92C1DF3844AA8CAC82FF729C2664"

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

def md5hex(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()

def xor_loop(data: bytes, key: bytes) -> bytes:
    return bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))

def interleave(data: bytes, key: bytes) -> bytes:
    n, m = len(data), len(key)
    return bytes(data[(2*i) % n] ^ key[(2*i+1) % m] for i in range(n))

def md5_output(digest: bytes) -> str:
    # Java BigInteger(1,digest) -> "%032x"
    return "%032x" % int.from_bytes(digest, "big")

def variants(params: bytes):
    v = []
    for keyname, key in (("VER", VER.encode()), ("DEV", DEV.encode()), ("UID", UID.encode())):
        for sl in (b"", SALT):
            v.append((f"V1 xor-{keyname}+salt{'' if sl else '(no)'}", md5hex(xor_loop(params, key) + sl)))
            v.append((f"V1b salt+xor-{keyname}", md5hex(sl + xor_loop(params, key))))
        v.append((f"V3 xor-{keyname} raw-md5", md5hex(xor_loop(params, key))))
        v.append((f"V2 interleave-{keyname}+salt", md5hex(interleave(params, key) + SALT)))
        v.append((f"V2b salt+interleave-{keyname}", md5hex(SALT + interleave(params, key))))
    # no-key combos
    v.append(("V4 params+salt", md5hex(params + SALT)))
    v.append(("V4b salt+params", md5hex(SALT + params)))
    v.append(("V4c params", md5hex(params)))
    v.append(("V4d params+VER+salt", md5hex(params + VER.encode() + SALT)))
    v.append(("V4e VER+params+salt", md5hex(VER.encode() + params + SALT)))
    # V2 with even/odd full swap variants on key side (key offset 0..3)
    for ko in range(4):
        v.append((f"V2x key-off{ko}+salt", md5hex(interleave(params, (VER.encode()*2)[ko:ko+len(VER)]) + SALT)))
    return v

def main():
    print("== 候选算法裁决（对真实 Pair 多对全量交叉）==")
    hit = []
    for params_s, sign in PAIRS:
        params = params_s.encode()
        v = variants(params)
        for name, cand in v:
            if cand == sign:
                hit.append((params_s[:40], name, sign))
    if hit:
        print("[!!!] 命中 %d 对:" % len(hit))
        for p, name, s in hit[:20]:
            print("   ", name, "|", p, "->", s)
    else:
        print("无任何一种候选命中 --- 需要重新检查算法结构")
        # 展示第一个 pair 的各候选值供人工比对
        params = PAIRS[0][0].encode()
        print("\nPair#1 各候选值 (target=%s):" % PAIRS[0][1])
        for name, cand in variants(params):
            mark = " <<<" if cand == PAIRS[0][1] else ""
            print("  %-34s %s%s" % (name, cand, mark))

if __name__ == "__main__":
    main()