#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析 ARM32 .so 的 PLT -> 导入符号映射。"""
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM

SO = r"F:\apk逆向,测试\转转\native\libsignLib.so"
e = ELFFile(open(SO, "rb"))

print("[sections]", [s.name for s in e.iter_sections()])
plt = e.get_section_by_name(".plt")
print("[.plt] addr=0x%x size=0x%x ent=%s" % (plt["sh_addr"], plt["sh_size"], plt["sh_entsize"]))
got = None
for nm in (".got.plt", ".got"):
    got = e.get_section_by_name(nm)
    if got:
        break
print("[got] %s addr=0x%x size=0x%x" % (got.name, got["sh_addr"], got["sh_size"]))

rel = None
for sec in e.iter_sections():
    if sec.name in (".rel.plt", ".rela.plt"):
        rel = sec
print("[rel] %s" % rel.name)
dynsym = e.get_section_by_name(".dynsym")

slots = []
for r in rel.iter_relocations():
    try:
        sym = dynsym.get_symbol(r["r_info_sym"]).name
    except Exception:
        sym = None
    slots.append((r["r_offset"], r["r_info_type"], sym))
print("jump slots: %d" % len(slots))

plt_addr = plt["sh_addr"]
print("\n== PLT entry -> symbol (assume 12B stride from .plt+0x20) ==")
for i, (off, typ, sym) in enumerate(slots):
    print("  entry#%02d  guess_plt=0x%x  got=0x%x type=%d  %s"
          % (i, plt_addr + 0x20 + 12 * i, off, typ, sym))

md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
print("\n== .plt disasm (first 8) ==")
n = 0
for ins in md.disasm(plt.data(), plt_addr):
    print("  0x%x  %-10s %s" % (ins.address, ins.mnemonic, ins.op_str))
    n += 1
    if n > 24:
        break
