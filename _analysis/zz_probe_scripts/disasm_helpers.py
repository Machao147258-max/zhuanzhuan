# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
with open(SO, 'rb') as f:
    elf = ELFFile(f)
    text = elf.get_section_by_name('.text')
    off = 0x73e0 - text['sh_addr'] + text['sh_offset']
    f.seek(off)
    data = f.read(0xc0 + 0x100)
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    for i in md.disasm(data, 0x73e0):
        print('0x%08x  %-12s %s' % (i.address, i.mnemonic, i.op_str))
        if i.address > 0x74c0:
            break