#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反推 7 字节 XOR 流：stream = 04 45 07 5b 58 42 0c，由 input(7B) 与 deviceId(22B) 生成。"""
import hashlib, itertools

IN = b"a=1&b=2"
DEV = b"testdeviceid0123456789"
STREAM = bytes.fromhex("0445075b58420c")
DIGEST_IN = bytes.fromhex("0445075b58420c") + b"smiletozz"
MD5_OUT = "001f7714f7c833144c4f00f5d8c200ff"


def check_md5(data):
    return hashlib.md5(data).hexdigest()


def main():
    print("[1] 验证 md5(stream+salt) == unidbg 输出")
    print("    md5 =", check_md5(DIGEST_IN), "match:", check_md5(DIGEST_IN) == MD5_OUT)

    print("\n[2] out[i] = IN[i] ^ DEV[(i+k)%22]")
    for k in range(len(DEV)):
        cand = bytes(IN[i] ^ DEV[(i + k) % len(DEV)] for i in range(len(IN)))
        if cand == STREAM:
            print("    MATCH k=%d" % k)

    print("\n[3] out[i] = DEV[(i+k)%22] ^ IN[(i+j)%7]")
    for k in range(len(DEV)):
        for j in range(len(IN)):
            cand = bytes(DEV[(i + k) % len(DEV)] ^ IN[(i + j) % len(IN)] for i in range(len(IN)))
            if cand == STREAM:
                print("    MATCH k=%d j=%d" % (k, j))

    print("\n[4] out[i] = IN[i] ^ K[i]，K = 各类候选密钥")
    ks = {
        "deviceId_md5": hashlib.md5(DEV).digest(),
        "deviceId_sha1": hashlib.sha1(DEV).digest(),
        "md5(dev+salt)": hashlib.md5(DEV + b"smiletozz").digest(),
        "md5(salt+dev)": hashlib.md5(b"smiletozz" + DEV).digest(),
    }
    for name, k in ks.items():
        for off in range(len(k)):
            cand = bytes(IN[i] ^ k[(i + off) % len(k)] for i in range(len(IN)))
            if cand == STREAM:
                print("    MATCH", name, "off", off)

    print("\n[5] 逐字节差值分析")
    print("    IN    :", " ".join("%02x" % c for c in IN))
    print("    STREAM:", " ".join("%02x" % c for c in STREAM))
    print("    IN^ST :", " ".join("%02x" % (a ^ b) for a, b in zip(IN, STREAM)))
    print("    DEV   :", " ".join("%02x" % c for c in DEV[:12]), "...")


if __name__ == "__main__":
    main()
