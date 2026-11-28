#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""反汇编 toBytes/getDigestedBytes/toHex(0x7f30-0x8120) 与 0x12dbd helper; dump rodata 0x14b20-0x14bc0"""
import sys, io, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True

def dis(addr, length, label):
    print("\n==== %s (%08x) ====" % (label, addr))
    for ins in md.disasm(data[addr:addr+length], addr):
        print("  %08x:  %-30s %s" % (ins.address, ins.mnemonic, ins.op_str))

dis(0x7f30, 0x8120-0x7f30, "toBytes+getDigestedBytes+toHex (0x7f30-0x8120)")
dis(0x12d80, 0x130, "0x12dbd helper region")

# find string refs: 0xcdf2+0x8163=0x14b55 ; 0xca2c+0x8165=0x14b91
print("\n== rodata bytes @0x14b40..0x14bc0 ==")
for a in range(0x14b40, 0x14bc0, 16):
    chunk = data[a:a+16]
    asc = ''.join(chr(b) if 0x20<=b<0x7f else '.' for b in chunk)
    print("  %08x: %-40s |%s|" % (a, chunk.hex(' '), asc))