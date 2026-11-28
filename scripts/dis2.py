# -*- coding: utf-8 -*-
import io
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from elftools.elf.elffile import ELFFile

SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\libsignLib.so'
f = open(SO, 'rb')
e = ELFFile(f)
# 找到包含 0x817c 的段
off = None
for seg in e.iter_segments():
    if seg['p_type'] == 'PT_LOAD':
        va, sz, fo = seg['p_vaddr'], seg['p_filesz'], seg['p_offset']
        if va <= 0x817c < va + sz:
            off = fo + (0x817c - va)
print("file offset", hex(off))
f.seek(off)
code = f.read(0xB4)
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
out = []
for i in md.disasm(code, 0x817c):
    out.append("0x%04x: %-8s %s" % (i.address, i.mnemonic, i.op_str))
io.open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\getsigndis.txt',
        'w', encoding='utf-8').write('\n'.join(out))
print("lines", len(out))
