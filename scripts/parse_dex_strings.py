# -*- coding: utf-8 -*-
import subprocess, sys, os, glob, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = os.path.join(WS, "zz12185_base.apk")

# 1. 直接解析 classes7.dex 字符串池，找 locallog/ZLogConceal 相关字符串
with zipfile.ZipFile(APK) as z:
    data = z.read("classes7.dex")
    print("classes7.dex size:", len(data))
    # dex 字符串池: 找到所有字符串
    # header: magic(8) checksum(4) sig(20) file_size(4) header_size(4) endian(4) link_size/off(8)
    # string_ids_size(4) at offset 56, string_ids_off at 60
    import struct
    string_ids_size = struct.unpack_from("<I", data, 56)[0]
    string_ids_off = struct.unpack_from("<I", data, 60)[0]
    print("string_ids:", string_ids_size, "off:", string_ids_off)
    hits = []
    for i in range(string_ids_size):
        off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
        # uleb128 length + utf16
        p = off
        s = ""
        try:
            while True:
                b = data[p]
                p += 1
                if b & 0x80 == 0:
                    l = b
                    break
            # utf16 编码
            u16 = data[p:p + l * 2]
            s = u16.decode("utf-16-le", errors="ignore")
        except Exception:
            continue
        if "locallog" in s or "ZLog" in s or "getCipherKey" in s or "ZLogKeyChain" in s:
            hits.append((i, s))
    for i, s in hits:
        print(f"  [{i}] {s}")
print("hit count:", len(hits))