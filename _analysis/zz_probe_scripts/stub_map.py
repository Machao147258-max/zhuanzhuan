# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
with open(SO, 'rb') as f:
    elf = ELFFile(f)
    dynsym = elf.get_section_by_name('.dynsym')
    got2sym = {}
    for secname in ['.rel.plt', '.rel.dyn']:
        sec = elf.get_section_by_name(secname)
        if not sec: continue
        for rel in sec.iter_relocations():
            if rel['r_info_sym']:
                sym = dynsym.get_symbol(rel['r_info_sym'])
                got2sym.setdefault(rel['r_offset'], sym.name)
    def read_va(addr, n):
        for sec in elf.iter_sections():
            if sec['sh_addr'] <= addr < sec['sh_addr'] + sec['sh_size']:
                f.seek(sec['sh_offset'] + (addr - sec['sh_addr']))
                return f.read(n)
        return None
    targets = [0x73e8,0x73f4,0x7400,0x740c,0x7418,0x7424,0x7430,0x743c,0x7448,0x7454,0x7460,0x746c,0x7478,0x749c,0x74a8,0x74b4,0x734c,0x7358,0x7364,0x737c,0x73b8]
    print('== stub disasm + GOT target ==')
    for t in targets:
        d = read_va(t & 0xfffffffe, 16)
        if not d: continue
        ins = list(md.disasm(d, t & 0xfffffffe))
        txt = '; '.join('%s %s' % (i.mnemonic, i.op_str) for i in ins[:3])
        # find ldr [pc,#imm] pattern thumb: ldr rX, [pc, #imm] -> target = align(addr+4)+imm
        got = None
        for i in ins:
            m = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', i.op_str)
            if m and i.mnemonic.startswith('ldr'):
                imm = int(m.group(1), 16)
                got = ((i.address + 4) & ~3) + imm
                break
        sym = got2sym.get(got if got else 0)
        print('0x%05x: %-45s got=%s -> %s' % (t, txt, ('0x%x'%got) if got else '?', sym or '?'))
    # 数据区 0x82f0 附近 64 字节原始
    print('\n== data near 0x82f0 ==')
    d = read_va(0x82f0, 64)
    print(d.hex())
    print('ascii:', ''.join(chr(c) if 32<=c<127 else '.' for c in d))
    # 找 smiletozz 的 VA
    for sec in elf.iter_sections():
        if sec['sh_type'] in ('SHT_PROGBITS',):
            f.seek(sec['sh_offset']); dd = f.read(sec['sh_size'])
            for pat in [b'smiletozz', b'57245B122E927B9DDD4B01CD67B9202B96C3ABED', b'getDeviceId']:
                idx = dd.find(pat)
                if idx >= 0:
                    print('found %r @ VA %08x (sec %s)' % (pat, sec['sh_addr']+idx, sec.name))