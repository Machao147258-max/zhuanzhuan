# -*- coding: utf-8 -*-
"""用 3 组已知 (input, md5_input) 反推变换；并确认最终 sign = MD5(X||smiletozz)"""
import hashlib, itertools

SALT = b"smiletozz"
CASES = [
    ("a=1&b=2", "0445075b58420c736d696c65746f7a7a", "001f7714f7c833144c4f00f5d8c200ff"),
    ("foo=bar&baz=qux", "031b071b071e404b5a0a584315581c736d696c65746f7a7a", "ed45e83b25e15e703298832edb6b0b9e"),
    ("x=1&y=2&z=3&k=v", "1a551f03490609125b170e135f425b736d696c65746f7a7a", "2865a478cb2ddfcb64c4bf8ed89587c1"),
]

# 1) 验证 sign = MD5(digest_input)
for inp, dh, want in CASES:
    d = hashlib.md5(bytes.fromhex(dh)).hexdigest()
    print("MD5(digest_input) =", d, "MATCH" if d == want else "NO")

# 2) 变换反推 K
DEV = b"testdeviceid0123456789"
for inp, dh, want in CASES:
    raw = bytes.fromhex(dh)[:-len(SALT)]
    k = bytes(a ^ b for a, b in zip(inp.encode(), raw))
    kmd5 = bytes(a ^ b for a, b in zip(inp.encode(), hashlib.md5(DEV).digest()))
    print("in=%-16r X=%s" % (inp, raw.hex()))
    print("   K=in^X =", k.hex(), repr(k))
    print("   test md5(dev) key:", kmd5 == raw)
