# -*- coding: utf-8 -*-
import io, sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from capstone.arm import ARM_OP_REG, ARM_OP_IMM, ARM_OP_MEM
from elftools.elf.elffile import ELFFile
from elftools.elf.sections import SymbolTableSection

SO = r'F:\apk逆向,测试\转转\native\libsignLib.so'
lo, hi = int(sys.argv[1], 16), int(sys.argv[2], 16)

e = ELFFile(open(SO, 'rb'))
# 找包含 getSign 的 .text
text = max([s for s in e.iter_sections() if s['sh_flags'] & 0x4],
           key=lambda s: s['sh_size'])
base = text['sh_addr']
blob = text.data()
off = lo - base
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
for ins in md.disasm(blob[off:hi - base], lo):
    print("0x%04x: %-12s %s" % (ins.address, ins.mnemonic, ins.op_str))
