#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""转转 12.13.0 请求签名算法 —— 纯 Python 复现（unidbg 真值对拍）。

算法（由 unidbg JNI 轨迹 + 静态反汇编交叉确认）:
    stream[i] = input_bytes[(2*i) % len(input)] ^ deviceId_bytes[(2*i+1) % len(deviceId)]
                for i in range(len(input))
    digest    = MD5(stream + b"smiletozz")
    sign      = BigInteger(1, digest) 经 String.format("%032x") 输出
              == digest.hex().rjust(32, "0")
"""
import hashlib

SALT = b"smiletozz"


def make_stream(payload: bytes, device_id: bytes) -> bytes:
    n, m = len(payload), len(device_id)
    return bytes(payload[(2 * i) % n] ^ device_id[(2 * i + 1) % m] for i in range(n))


def get_sign(payload: str, device_id: str) -> str:
    data = payload.encode("utf-8")
    did = device_id.encode("utf-8")
    stream = make_stream(data, did)
    digest = hashlib.md5(stream + SALT).digest()
    return "%032x" % int.from_bytes(digest, "big")


def main():
    cases = [
        ("a=1&b=2", "testdeviceid0123456789", "001f7714f7c833144c4f00f5d8c200ff"),
        ("foo=bar&baz=qux", "testdeviceid0123456789", "ed45e83b25e15e703298832edb6b0b9e"),
    ]
    ok = True
    for payload, dev, expect in cases:
        got = get_sign(payload, dev)
        flag = "OK " if got == expect else "MISMATCH"
        ok &= got == expect
        print("[%s] %-16s dev=%-22s -> %s" % (flag, payload, dev, got))
        if got != expect:
            print("        expect:", expect)
    print("\n[=] all matched:", ok)


if __name__ == "__main__":
    main()
