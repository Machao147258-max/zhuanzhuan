# -*- coding: utf-8 -*-
import hashlib
SALT = b"smiletozz"
CASES = [
    (b"a=1&b=2", b"testdeviceid0123456789", "0445075b58420c"),
    (b"foo=bar&baz=qux", b"testdeviceid0123456789", "031b071b071e404b5a0a584315581c"),
    (b"x=1&y=2&z=3&k=v", b"abcdef012345", "1a551f03490609125b170e135f425b"),
]
CASES = [(i, d, bytes.fromhex(x)) for i, d, x in CASES]

def ks(seed, n, h=hashlib.md5):
    out = b""
    cur = seed
    while len(out) < n:
        cur = h(cur).digest()
        out += cur
    return out[:n]

HYPS = {
    "dev":         lambda i, c, d: d[i % len(d)],
    "md5(dev)":    lambda i, c, d: hashlib.md5(d).digest()[i % 16],
    "sha1(dev)":   lambda i, c, d: hashlib.sha1(d).digest()[i % 20],
    "md5chain":    lambda i, c, d: ks(d, 64)[i],
    "sha1chain":   lambda i, c, d: ks(d, 64, hashlib.sha1)[i],
    "dev+salt":    lambda i, c, d: (d + SALT)[i % (len(d) + 9)],
    "md5(dev+salt)": lambda i, c, d: hashlib.md5(d + SALT).digest()[i % 16],
    "md5(salt+dev)": lambda i, c, d: hashlib.md5(SALT + d).digest()[i % 16],
}

for name, f in HYPS.items():
    good = all(bytes(c ^ f(i, c, d) for i, c in enumerate(inp)) == X for inp, d, X in CASES)
    print("%-14s %s" % (name, "HIT" if good else "-"))

for inp, d, X in CASES:
    K = bytes(a ^ b for a, b in zip(inp, X))
    print(repr(inp), "K=", K.hex(), "devlen", len(d))
