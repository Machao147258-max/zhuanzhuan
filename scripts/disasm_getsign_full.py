#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""完整反汇编 libsignLib.so 的 Java_..._getSign（Thumb, 0x817c, size=380），标注内部调用。"""
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

SO = r"F:\apk逆向,测试\转转\native\libsignLib.so"
e = ELFFile(open(SO, "rb"))
text = e.get_section_by_name(".text")
data, base = text.data(), text["sh_addr"]

syms = {}
for s in e.get_section_by_name(".symtab").iter_symbols() if e.get_section_by_name(".symtab") else []:
    if s.name:
        syms[s["st_value"] & ~1] = s.name
for s in e.get_section_by_name(".dynsym").iter_symbols():
    if s.name and s["st_value"]:
        syms.setdefault(s["st_value"] & ~1, s.name)

sym = next(s for s in e.get_section_by_name(".dynsym").iter_symbols()
           if "SignUtil_getSign" in s.name)
va = sym["st_value"] & ~1
size = sym["st_size"]

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
for ins in md.disasm(data[va - base: va - base + size], va):
    note = ""
    if ins.mnemonic in ("bl", "blx") and ins.op_str.startswith("#"):
        t = int(ins.op_str[1:], 16)
        note = "   ; -> " + syms.get(t & ~1, "sub_%x" % t)
    elif ins.mnemonic == "ldr" and "[pc" in ins.op_str:
        note = "   ; lit"
    print("  0x%x  %-10s %s%s" % (ins.address, ins.mnemonic, ins.op_str, note))
print("\n[=] size disassembled:", size)
