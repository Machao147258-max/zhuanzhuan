#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""通过 .plt 桩内部计算 GOT 地址，精确映射 PLT 桩 -> 导入符号（ARM32）。"""
import re
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM

SO = r"F:\apk逆向,测试\转转\native\libsignLib.so"
e = ELFFile(open(SO, "rb"))
plt = e.get_section_by_name(".plt")
dynsym = e.get_section_by_name(".dynsym")

got2sym = {}
for sec in e.iter_sections():
    if sec.name in (".rel.plt", ".rela.plt", ".rel.dyn", ".rela.dyn"):
        for r in sec.iter_relocations():
            try:
                nm = dynsym.get_symbol(r["r_info_sym"]).name
            except Exception:
                nm = None
            if nm:
                got2sym[r["r_offset"]] = nm


def imm(op):
    m = re.findall(r"#(0x[0-9a-fA-F]+|\d+)", op)
    return int(m[-1], 0) if m else 0


md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
insns = list(md.disasm(plt.data(), plt["sh_addr"]))

print("== PLT stubs ==")
i = 0
while i < len(insns):
    a = insns[i]
    if a.mnemonic == "add" and a.op_str.startswith("ip, pc,") and i + 2 < len(insns):
        A = imm(a.op_str)
        B = imm(insns[i + 1].op_str)
        C = imm(insns[i + 2].op_str)
        got = (a.address + 8) + A + B + C
        print("  0x%x -> got 0x%x  %s" % (a.address, got, got2sym.get(got, "?")))
        i += 3
    else:
        i += 1
