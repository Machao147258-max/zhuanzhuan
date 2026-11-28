# -*- coding: utf-8 -*-
# 扫描 APK 全部 dex 找 locallog / ZLog / getCipherKey / 以及 JNI 导出相关字符串
import sys, os, zipfile, struct
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
WS = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
APK = os.path.join(WS, "zz12185_base.apk")
KEYS = ("locallog", "ZLog", "getCipherKey", "ZLogKeyChain", "cipher", "localSignature")

def iter_strings(data):
    string_ids_size = struct.unpack_from("<I", data, 56)[0]
    string_ids_off = struct.unpack_from("<I", data, 60)[0]
    for i in range(string_ids_size):
        try:
            off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
            p = off
            while True:
                b = data[p]; p += 1
                if b & 0x80 == 0:
                    l = b; break
                # 多字节 uleb 暂简化
            u16 = data[p:p + l * 2]
            s = u16.decode("utf-16-le", errors="ignore")
            yield s
        except Exception:
            continue

with zipfile.ZipFile(APK) as z:
    for n in z.namelist():
        if not (n.startswith("classes") and n.endswith(".dex")):
            continue
        data = z.read(n)
        found = []
        for s in iter_strings(data):
            if any(k in s for k in KEYS):
                found.append(s)
        if found:
            print(f"=== {n} ({len(data)}B) ===")
            for s in found[:60]:
                print("  ", s[:160])