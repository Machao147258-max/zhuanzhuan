#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修正 Thumb 起点后反汇编核心函数 + dump 常量字符串"""
import sys, io, struct
from capstone import *
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r"F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a\libsignLib.so"
data = open(SO, "rb").read()

# PLT stub -> index (stub N @ 0x7334+N*12)
def stub_index(addr):
    if addr >= 0x7334 and (addr-0x7334) % 12 == 0:
        return (addr-0x7334)//12
    return None

# 从 .rel.plt 读符号名
dynstr_off = 0x1880
rel_plt = []
for i in range(0x310//8):
    off = 0x7010 + i*8
    r_offset, r_info = struct.unpack_from('<II', data, off)
    sym_idx = r_info >> 8
    sym_off = 0x1f0 + sym_idx*16
    st_name, = struct.unpack_from('<I', data, sym_off)
    end = data.index(b'\x00', dynstr_off + st_name)
    rel_plt.append((r_offset, data[dynstr_off+st_name:end].decode('utf-8','replace')))

def stub_sym(addr):
    i = stub_index(addr)
    if i is not None and i < len(rel_plt):
        return "PLT[%d]=%s" % (i, rel_plt[i][1])
    return None

funcs = [
    (0x7a34, 0x7ec1, "get_app_sign_sha1"),
    (0x7f30, 0x7fa8, "toBytes"),
    (0x7fa8, 0x804c, "getDigestedBytes"),
    (0x804c, 0x8120, "toHex"),
    (0x8120, 0x814c, "getMD5"),
    (0x814c, 0x817c, "getDevID"),
    (0x817c, 0x82f9, "Java_getSign"),
]

out = []
for start, end, label in funcs:
    code = data[start:end]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    out.append("\n==== %s (%08x-%08x) ====" % (label, start, end))
    for i in md.disasm(code, start | 1):
        s = stub_sym((i.address + 1) & ~1)
        extra = (" ; -> " + s) if s else ""
        out.append("  %08x: %-26s %s%s" % (i.address, i.mnemonic, i.op_str, extra))

text = "\n".join(out)
open(r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\disasm_core2.txt","w",encoding="utf-8",newline="\n").write(text)
print("written", len(text))

# dump rodata strings (rodata off ~ 0xb7?? need find). scan all printable runs >=4 in file region 0x7000-0x7a34 (.text ends 0x7a34? actually rodata)
print("\n=== printable strings in .text region 0x7000-0x7a34 ===")
seen = set()
for addr in range(0x7000, 0x7a34):
    c = data[addr]
    if 0x20 <= c < 0x7f:
        end = addr
        while end < 0x7a34 and 0x20 <= data[end] < 0x7f:
            end += 1
        if end - addr >= 4 and (addr, end) not in seen:
            seen.add((addr, end))
            print("  %04x: %r" % (addr, data[addr:end].decode('ascii')))
        addr = end