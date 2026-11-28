# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from elftools.elf.elffile import ELFFile
from capstone import *
SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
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
    # dump rodata/data at 0x82f0
    def read_va(addr, n):
        for sec in elf.iter_sections():
            if sec['sh_addr'] <= addr < sec['sh_addr'] + sec['sh_size']:
                f.seek(sec['sh_offset'] + (addr - sec['sh_addr']))
                return f.read(n)
        return None
    for a in (0x82f0, 0x82fa, 0x8300, 0x8350):
        d = read_va(a, 32)
        if d:
            print('VA %08x:' % a, d.hex(), '| ascii:', ''.join(chr(c) if 32 <= c < 127 else '.' for c in d))
    # 找 .rodata 里所有字符串
    print('\n== strings in .rodata/.data ==')
    for secname in ['.rodata', '.data', '.bss']:
        sec = elf.get_section_by_name(secname)
        if not sec: continue
        f.seek(sec['sh_offset'])
        data = f.read(sec['sh_size'])
        # find printable strings >= 4
        cur = b''; start = 0
        strs = []
        for i, b in enumerate(data):
            if 32 <= b < 127:
                if not cur: start = i
                cur += bytes([b])
            else:
                if len(cur) >= 4:
                    strs.append((sec['sh_addr'] + start, cur))
                cur = b''
        print('-- %s: %d strings' % (secname, len(strs)))
        for a, s in strs:
            print('   VA %08x: %r' % (a, s))
    # PLT 解析：dump .plt 全部 slot
    plt = elf.get_section_by_name('.plt')
    if plt:
        f.seek(plt['sh_offset'])
        pdata = f.read(plt['sh_size'])
        md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
        print('\n== .plt slots ==')
        gotrefs = []
        for i in md.disasm(pdata, plt['sh_addr']):
            m = re.search(r'\[pc, #(0x[0-9a-fA-F]+)\]', i.op_str)
            if i.mnemonic == 'ldr' and m:
                imm = int(m.group(1), 16)
                got = (i.address + 4 + imm) & 0xfffffffe
                gotrefs.append((i.address, got))
        # group by 16-byte slot boundaries (first slot is header?)
        base = plt['sh_addr']
        slotof = {}
        for ad, got in gotrefs:
            slot = (ad - base) // 16
            slotof[slot] = got
        for slot in sorted(slotof):
            got = slotof[slot]
            name = got2sym.get(got & 0xfffffffc, '?')
            print('   slot %2d %08x -> got %08x -> %s' % (slot, base + slot*16, got, name))