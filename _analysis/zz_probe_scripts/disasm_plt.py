# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
with open(SO, 'rb') as f:
    elf = ELFFile(f)
    plt = elf.get_section_by_name('.plt')
    f.seek(plt['sh_offset'])
    data = f.read(plt['sh_size'])
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    for i in md.disasm(data, plt['sh_addr']):
        print('0x%08x  %-10s %s' % (i.address, i.mnemonic, i.op_str))
        if i.address > 0x74c0:
            break