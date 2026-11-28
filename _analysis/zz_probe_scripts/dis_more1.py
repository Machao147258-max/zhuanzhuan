#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""补反汇编: toBytes(0x7f30)/getDigestedBytes(0x7fa8)/toHex(0x804c)/get_app_sign_sha1(0x7a34) + 0x12dbd 区域 + 常量池"""
import sys, io, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True

def dis(addr, length=0x200, label=""):
    off = addr
    print("\n==== %s (%08x) ====" % (label, addr))
    for ins in md.disasm(data[off:off+length], addr):
        print("  %08x:  %-28s %s" % (ins.address, ins.mnemonic + " " + ins.op_str if False else (ins.mnemonic + " " + ins.op_str), ""))

# 常量池 0x8153-0x817c 区域的字
print("== const pool around getDevID ==")
for a in range(0x8150, 0x8180, 4):
    v = struct.unpack_from('<I', data, a)[0]
    # 若指向文件内地址则显示字符串
    tag = ""
    if 0x7000 <= v < len(data):
        s = data[v:v+64]
        if all(0x20 <= b < 0x7f for b in s):
            tag = " -> %r" % s.split(b'\x00')[0].decode()
        elif b'\x00' in s:
            pre = s.split(b'\x00')[0]
            if all(0x20 <= b < 0x7f for b in pre):
                tag = " -> %r(utf16?)" % pre.decode()
    print("  %08x: %08x%s" % (a, v, tag))

# 完整 dump 关键函数段
dis(0x7a34, 0x7f30-0x7a34, "get_app_sign_sha1(0x7a34-0x7f30)")
dis(0x7f30, 0x81c0-0x7f30, "toBytes/getDigestedBytes/toHex/getMD5/getDevID")
dis(0x12d80, 0x140, "0x12dbd region")