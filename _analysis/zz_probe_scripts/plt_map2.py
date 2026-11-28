# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
with open(SO, 'rb') as f:
    elf = ELFFile(f)
    dynsym = elf.get_section_by_name('.dynsym')
    # GOT 槽 -> 符号名（rel.plt 的 r_offset 是 GOT 地址）
    got2sym = {}
    for secname in ['.rel.plt', '.rel.dyn']:
        sec = elf.get_section_by_name(secname)
        if not sec: continue
        for rel in sec.iter_relocations():
            if rel['r_info_sym']:
                sym = dynsym.get_symbol(rel['r_info_sym'])
                got2sym.setdefault(rel['r_offset'], sym.name)
    plt = elf.get_section_by_name('.plt')
    f.seek(plt['sh_offset'])
    data = f.read(plt['sh_size'])
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    print('== each plt entry (12B): load-got -> symbol ==')
    # ARM PLT entry (thumb2): typically 12 bytes? use disasm and find ldr [pc, #imm]
    got_addrs = {}
    for i in md.disasm(data, plt['sh_addr']):
        if i.mnemonic.startswith('ldr') and 'pc' in i.op_str:
            m = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', i.op_str)
            if m:
                imm = int(m.group(1),16)
                # thumb: pc = addr+4, then align
                base = i.address + 4
                got = (base + imm) & 0xfffffffe
                got_addrs[i.address] = got
    # .plt start: 0x7320; first entry 16 bytes header? try entries at 0x7320+0, 16, 32...
    for base in [plt['sh_addr'], plt['sh_addr']+12]:
        print('-- assuming header %d --' % (base - plt['sh_addr']))
        for off in range(0, plt['sh_size']-12, 12):
            a = base + off
            got = None
            ins = [ad for ad in got_addrs if a <= ad < a+12]
            for ad in ins:
                got = got_addrs[ad]
            sym = got2sym.get(got & 0xfffffffe) if got else None
            if sym:
                print('  %08x -> %s' % (a, sym))
    # 特别关注 getSign 中所有 blx 目标
    print('\n== getSign blx targets ==')
    for tgt in [0x7358,0x7364,0x737c,0x73b8,0x73e8,0x73f4,0x7400,0x740c,0x7418,0x7424,0x7430,0x743c,0x7448,0x7454,0x7460,0x746c,0x7478,0x749c,0x74a8,0x74b4]:
        # find symbol whose PLT entry near tgt
        sym = None
        for gp, name in got2sym.items():
            pass
        # map via disasm location
        print('  0x%x' % tgt)