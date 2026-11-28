#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证假设：getSign = md5( XOR 流 + 'smiletozz' ) 的各种排列，与 unidbg 结果对齐。"""
import hashlib, itertools

INPUT = b"a=1&b=2"
DEV = b"testdeviceid0123456789"
SALT = b"smiletozz"
TARGET = "001f7714f7c833144c4f00f5d8c200ff"


def xor_stream(a, b, shift_a, shift_b):
    """out[i] = a[(i+shift_a)%len(a)] ^ b[(i+shift_b)%len(b)], i in range(len(a))"""
    return bytes(a[(i + shift_a) % len(a)] ^ b[(i + shift_b) % len(b)] for i in range(len(a)))


def variants():
    for shift_a, shift_b in itertools.product((0, 1), (0, 1)):
        stream = xor_stream(INPUT, DEV, shift_a, shift_b)
        yield "stream(s=%d,d=%d)+salt" % (shift_a, shift_b), stream + SALT
        yield "salt+stream(s=%d,d=%d)" % (shift_a, shift_b), SALT + stream
        yield "stream(s=%d,d=%d)" % (shift_a, shift_b), stream
        yield "md5hex+stream(s=%d,d=%d)" % (shift_a, shift_b), hashlib.md5(stream).hexdigest().encode()
    yield "input+salt", INPUT + SALT
    yield "salt+input", SALT + INPUT
    yield "dev+input+salt", DEV + INPUT + SALT
    yield "input+dev+salt", INPUT + DEV + SALT


def fmt_like_java(digest: bytes, alg="md5") -> str:
    """BigInteger(1,digest) 经 %032x 输出等价于左侧补 0 的 hex（去掉前导符号处理）。"""
    return digest.hex()


def main():
    target = TARGET.lower()
    for name, data in variants():
        for alg in ("md5", "sha1"):
            h = hashlib.new(alg, data).digest()
            cand = h.hex()
            mark = "  <<< MATCH" if cand.lstrip("0") == target.lstrip("0") else ""
            if mark or (alg == "md5" and "stream(s=0,d=1)" in name):
                print("%-34s %-4s %s%s" % (name, alg, cand, mark))
    print("\n[target]", target)


if __name__ == "__main__":
    main()
