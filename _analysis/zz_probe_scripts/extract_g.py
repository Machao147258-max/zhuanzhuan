# -*- coding: utf-8 -*-
"""从 dump_g_out.txt 提取 getDeviceId 方法与 UUID/64hex 逻辑。"""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
txt = open(r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\dump_g_out.txt", encoding='utf-8').read()
lines = txt.splitlines()
i = 0
while i < len(lines):
    m = re.match(r"\s+M (getDeviceId|getDeviceID|resetDeviceId|clinit|\S+)\s", lines[i])
    if m and "getDevice" in lines[i]:
        print(">>> " + lines[i])
        j = i + 1
        while j < len(lines) and not re.match(r"\s+M ", lines[j]):
            print(lines[j])
            j += 1
        i = j
        continue
    i += 1

print("\n=== UUID / 64-hex / ZHUANZHUAN 引用 ===")
for ln in lines:
    if any(k in ln for k in ("UUID", "randomUUID", "toUpperCase", "const/16 v1, 64", "ZHUANZHUAN", "Unique", "substring", "MessageDigest", "SHA", "getAndroidID")):
        print(ln)