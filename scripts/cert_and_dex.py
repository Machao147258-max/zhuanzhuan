#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PKCS#7 内嵌证书提取 + 证书 SHA1 计算 + 定位 dex 中的关键类。"""
import zipfile, hashlib, io, re

APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"


def der_len(b, i):
    n = b[i]; i += 1
    if n < 0x80:
        return n, i
    k = n & 0x7f
    return int.from_bytes(b[i:i + k], 'big'), i + k


def tlv(b, i=0):
    tag = b[i]; l, j = der_len(b, i + 1)
    return tag, j, j + l


def certs_from_pkcs7(blob):
    tag, i, end = tlv(blob, 0)          # ContentInfo SEQUENCE
    out = []
    # 遍历 ContentInfo 子元素：OID(contentType) + [0](content)
    while i < end:
        t, s, e = tlv(blob, i)
        if t == 0xA0:                    # [0] explicit content = SignedData
            j = s
            while j < e:
                tt, ss, ee = tlv(blob, j)
                if tt == 0x30:           # SignedData SEQUENCE
                    k = ss
                    while k < ee:
                        t3, s3, e3 = tlv(blob, k)
                        if t3 == 0xA0:   # certificates [0] IMPLICIT SET
                            m = s3
                            while m < e3:
                                t4, s4, e4 = tlv(blob, m)
                                if t4 == 0x30:
                                    out.append(blob[m:e4])
                                m = e4
                        k = e3
                j = ee
        i = e
    return out


def main():
    z = zipfile.ZipFile(APK)
    for name in z.namelist():
        if re.match(r"META-INF/.*\.(RSA|DSA|EC)$", name):
            blob = z.read(name)
            cs = certs_from_pkcs7(blob)
            print("[=] %s : %d cert(s)" % (name, len(cs)))
            for c in cs:
                p = r"F:\apk逆向,测试\转转\native\signing_cert.der"
                open(p, "wb").write(c)
                print("    cert %d bytes  SHA1=%s  SHA256=%s" %
                      (len(c), hashlib.sha1(c).hexdigest().upper(), hashlib.sha256(c).hexdigest().upper()))
            # PKCS#7 签名块整体（未压缩）SHA1 也常见
    # dex 定位
    print("\n[=] dex search")
    for n in sorted(x for x in z.namelist() if re.fullmatch(r"classes\d*\.dex", x)):
        d = z.read(n)
        hits = [s for s in (b"com/zhuanzhuan/sign/SignUtil", b"ZLogConceal", b"libhttpFileReader", b"smiletozz") if s in d]
        if hits:
            print("   %-14s %s" % (n, [h.decode() for h in hits]))


if __name__ == "__main__":
    main()
