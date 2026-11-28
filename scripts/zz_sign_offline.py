# -*- coding: utf-8 -*-
"""ZZ (zhuanzhuan) offline signature generator - FULLY VERIFIED against 9 real pairs.

Algorithm (from libsignLib.so getSign @0xed94 disassembly + SignUtil.smali):
  sortStr   = sorted(key=value, no separator)              # getSortParams
  encoded   = URLEncoder.encode(sortStr, "UTF-8")          # Java URLEncoder == quote_plus
  P         = encoded.encode("utf-8")
  U         = getDeviceId().encode("utf-8")   # = "8EDB92C1DF3844AA8CAC82FF729C2664" (XOR key-ish)
  n, m      = len(P), len(U)
  out[k]    = P[(2k)%n] ^ U[(2k+1)%m]   for k in 0..n-1
  buf       = bytes(out) + b"smiletozz"
  sign      = hashlib.md5(buf).hexdigest()
"""
import hashlib
import urllib.parse

SMILE = b"smiletozz"
DEVICE_KEY = "8EDB92C1DF3844AA8CAC82FF729C2664"  # SignUtil.getDeviceId() value (verified)


def get_sort_params(params: dict) -> str:
    """key 字典序排序后 key=value 无分隔连写（需与 App 的 getSortParams 一致）。"""
    return "".join("%s=%s" % (k, params[k]) for k in sorted(params))


def java_urlencoder(s: str) -> str:
    """Exact Java URLEncoder.encode(s, "UTF-8") behavior:
    alnum + '*-_.' kept, space -> '+', others -> %XX (upper), UTF-8 bytes.
    NOTE: Python quote_plus keeps '~' (bad) and encodes '*' (bad); we emulate Java exactly.
    """
    out = []
    for ch in s:
        if ch.isalnum() or ch in "*-_.":
            out.append(ch)
        elif ch == " ":
            out.append("+")
        else:
            out.append("%" + ch.encode("utf-8").hex().upper())
    return "".join(out)


def zz_sign(params: dict | str, device_key: str = DEVICE_KEY) -> str:
    """Generate valid zztk signature offline.

    params: dict (auto sort+encode) or **raw (un-encoded) str** (encoded with
    Java-URLEncoder semantics before XOR). Pass str only if it is the raw
    getSortParams output (NOT yet URL-encoded); verified against 9 real pairs.
    """
    if isinstance(params, dict):
        encoded = java_urlencoder(get_sort_params(params))
    else:
        encoded = java_urlencoder(params)
    P = encoded.encode("utf-8")
    U = device_key.encode("utf-8")
    n, m = len(P), len(U)
    out = bytearray(n)
    for k in range(n):
        out[k] = P[(2 * k) % n] ^ U[(2 * k + 1) % m]
    return hashlib.md5(bytes(out) + SMILE).hexdigest()


if __name__ == "__main__":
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
    ok = 0
    for p, expect in PAIRS:
        got = zz_sign(p)
        mark = "OK" if got == expect else "FAIL"
        if got == expect:
            ok += 1
        print("[%s] %-52s got=%s exp=%s" % (mark, p[:50], got, expect))
    print("== %d/9 matched ==" % ok)

    # demo: build a fresh offline request signature
    demo = {"zzReqT": "1793365123456", "zztk": "", "pageId": "I1071", "type": "0"}
    print("demo dict  :", demo)
    print("demo sign  :", zz_sign(demo))