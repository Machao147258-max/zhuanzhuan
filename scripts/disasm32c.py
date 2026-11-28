#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 getSign (Thumb, 奇符号位) 起线性反汇编，直到函数返回，输出调用关系。"""
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
import re

SO = r"F:\apk逆向,测试\转转\native\libsignLib.so"
f = open(SO, "rb")
e = ELFFile(f)
text = e.get_section_by_name(".text")
data = text.data()
base = text["sh_addr"]
END = base + len(data)

sym = None
for s in e.get_section_by_name(".dynsym").iter_symbols():
    if "getSign" in s.name:
        sym = s
va = sym["st_value"] & ~1
print("[sym] %s thumb @0x%x" % (sym.name, va))

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
md.skipdata = True

start_off = va - base
funcs = set()
n = 0
for ins in md.disasm(data[start_off:], va):
    print("  0x%x  %-8s %s" % (ins.address, ins.mnemonic, ins.op_str))
    if ins.mnemonic in ("bl", "blx") and ins.op_str.startswith("#"):
        tgt = int(ins.op_str[1:], 16)
        funcs.add(tgt)
    if ins.mnemonic in ("bx",) and "lr" in ins.op_str:
        print("[=] return @0x%x" % ins.address)
        break
    if ins.mnemonic.startswith("pop") and "pc" in ins.op_str:
        print("[=] pop-pc return @0x%x" % ins.address)
        break
    n += 1
    if n > 400:
        break

print("\n[=] 内部调用目标:", ", ".join("0x%x" % x for x in sorted(funcs)))
