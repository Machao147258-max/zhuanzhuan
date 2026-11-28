#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""精确定位 PLT stub 地址 -> 导入函数"""
import sys, io, struct, string
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()
endian = '<'
# 该 stub 地址集合（Java_getSign 引用的）
stubs = [0x73e8, 0x73f4, 0x7400, 0x740c, 0x7418, 0x7424, 0x7430]
# .plt 段: addr 0x7320, off 0x7320, size 0x4ac
# 打印 0x7320-0x77cc 的原始词
print("=== .plt raw 0x7320-0x77cc ===")
for a in range(0x7320, 0x77cc, 4):
    off = a  # same as addr in this file
    w = struct.unpack_from('<I', data, off)[0]
    print("%08x: %08x" % (a, w))

# rel.plt r_offset -> sym
rel = []
for i in range(0x310//8):
    off = 0x7010 + i*8
    r_offset, r_info = struct.unpack_from('<II', data, off)
    rel.append((r_offset, r_info >> 8))
# 打印 stub 上下文中的 GOT slot 值（初始 PLT0 填充值，即 stub 跳转目标指针）
print("\n=== GOT slots for rel.plt (r_offset -> value before resolve) ===")
for r_offset, symi in rel:
    # .got off = 0x18dfc, addr 0x19dfc -> delta = addr - 0x1000
    goff = 0x18dfc + (r_offset - 0x19dfc)
    v = struct.unpack_from('<I', data, goff)[0]
    print("got@%08x(off %08x) val=%08x" % (r_offset, goff, v))