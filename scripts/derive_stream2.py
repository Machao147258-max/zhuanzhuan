#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""暴力搜索 out[i] = A[(a*i+b)%nA] ^ B[(c*i+d)%nB] 形式的索引规则。"""
import itertools

IN = b"a=1&b=2"
DEV = b"testdeviceid0123456789"
STREAM = bytes.fromhex("0445075b58420c")
N = 7

SRC = {"IN": IN, "DEV": DEV}


def main():
    hits = []
    for na, A in SRC.items():
        for nb, B in SRC.items():
            for a in range(0, 8):
                for b in range(0, len(A) + 1):
                    for c in range(0, 8):
                        for d in range(0, len(B) + 1):
                            ok = True
                            for i in range(N):
                                if (A[(a * i + b) % len(A)] ^ B[(c * i + d) % len(B)]) != STREAM[i]:
                                    ok = False
                                    break
                            if ok:
                                hits.append((na, nb, a, b, c, d))
    print("[*] 线性索引匹配数:", len(hits))
    for h in hits[:20]:
        print("    out[i] = %s[(%d*i+%d)%%%d] ^ %s[(%d*i+%d)%%%d]" % (
            h[0], h[2], h[3], len(SRC[h[0]]), h[1], h[4], h[5], len(SRC[h[1]])))

    print("\n[*] 假设 out 长度 = len(DEV)=22 时前 7 字节（循环基于 DEV 长度）")
    for nb, B in SRC.items():
        cand = bytes(DEV[i % len(DEV)] ^ B[i % len(B)] for i in range(22))
        if cand[:7] == STREAM:
            print("    MATCH base=DEV, other=", nb)


if __name__ == "__main__":
    main()
