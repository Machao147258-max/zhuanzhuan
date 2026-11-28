#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建真实 .plt 桩布局 + 手动解码 Thumb-2 BL/BLX 目标（修正 capstone 偏差）"""
import struct
from capstone import *

PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
data = open(PATH, 'rb').read()

def parse_elf(data):
    e_shoff = struct.unpack_from('<I', data, 0x20)[0]
    e_shentsize = struct.unpack_from('<H', data, 0x2e)[0]
    e_shnum = struct.unpack_from('<H', data, 0x30)[0]
    e_shstrndx = struct.unpack_from('<H', data, 0x32)[0]
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        secs.append(struct.unpack_from('<IIIIIIIIII', data, off))
    shstr_off, shstr_size = secs[e_shstrndx][4], secs[e_shstrndx][5]
    shstr = data[shstr_off:shstr_off + shstr_size]
    out = {}
    for i, sh in enumerate(secs):
        nm = shstr[sh[0]:shstr.index(b'\x00', sh[0])].decode('utf-8', 'replace')
        out[nm] = {'addr': sh[3], 'off': sh[4], 'size': sh[5]}
    return out

secs = parse_elf(data)
PLT_A, PLT_SZ = secs['.plt']['addr'], secs['.plt']['size']
TEXT_A = secs['.text']['addr']

# .rel.plt: 解析 r_offset(GOT) -> 符号顺序
rel_off, rel_sz = secs['.rel.plt']['off'], secs['.rel.plt']['size']
relocs = []
for i in range(rel_sz // 8):
    r_offset, r_info = struct.unpack_from('<II', data, rel_off + i * 8)
    relocs.append((r_offset, r_info & 0xff, r_info >> 8))  # offset, type, symidx

# 符号表 .dynsym
dynsym_off, dynsym_sz = secs['.dynsym']['off'], secs['.dynsym']['size']
dynstr_off, dynstr_sz = secs['.dynstr']['off'], secs['.dynstr']['size']
dynstr = data[dynstr_off:dynstr_off + dynstr_sz]
sym_names = []
for i in range(dynsym_sz // 16):
    st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from('<IIIBBH', data, dynsym_off + i * 16)
    nm = dynstr[st_name:dynstr.index(b'\x00', st_name)].decode('utf-8', 'replace')
    sym_names.append(nm)

rel_syms = [sym_names[ri[2]] for ri in relocs]
print("== .rel.plt reloc GOT 顺序（共%d条）==" % len(rel_syms))
for i, (r, s) in enumerate(zip(relocs, rel_syms)):
    print(f"  rel#{i:2d} got=0x{r[0]:06x} type={r[1]:2d} {s}")

# 反汇编 .plt（Thumb 与 ARM 都试，观察布局）
def dis(d, base, off, size, mode, label):
    code = data[off:off + size]
    md = Cs(CS_ARCH_ARM, mode)
    print(f"\n== {label} (mode={'ARM' if mode==CS_MODE_ARM else 'Thumb'}) ==")
    for ins in md.disasm(code, base):
        print(f"  0x{ins.address:06x}: {ins.bytes.hex():16s} {ins.mnemonic:10s} {ins.op_str}")

dis(data, PLT_A, secs['.plt']['off'], 0x60, CS_MODE_ARM, '.plt head ARM')
dis(data, PLT_A, secs['.plt']['off'], 0x80, CS_MODE_THUMB, '.plt head Thumb')

# Thumb-2 BL/BLX 手动解码
def decode_bl_blx(code_bytes, addr):
    """输入 4 字节小端 + 指令地址；返回 ('bl'|'blx', target) 或 None"""
    hw1 = code_bytes[0] | (code_bytes[1] << 8)
    hw2 = code_bytes[2] | (code_bytes[3] << 8)
    if (hw1 & 0xF800) != 0xF000:      # 11110
        return None
    if (hw2 & 0xD000) != 0xD000:      # 11 J1 1/0 J2 ... 高位 1101
        return None
    # HW2 高4位应为 1110 (BLX bit12=0) 或 1111? 实际: 11 J1 (1|0) J2 => 0xC000|(J1<<13)|((1|0)<<12)|(J2<<11)
    opcode = (hw2 >> 12) & 0xF
    if opcode != 0xE:                 # 1110
        return None
    S = (hw1 >> 10) & 1
    imm10 = hw1 & 0x3FF
    J1 = (hw2 >> 13) & 1
    bit12 = (hw2 >> 12) & 1           # 1=BL, 0=BLX
    J2 = (hw2 >> 11) & 1
    imm11 = hw2 & 0x7FF
    I1 = (~(J1 ^ S)) & 1
    I2 = (~(J2 ^ S)) & 1
    imm = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1) | 0
    # 26 位有符号
    if imm & (1 << 25):
        imm -= (1 << 26)
    if bit12 == 1:  # BL: 目标 bit0=0, PC=addr+4 (Align4)
        pc = (addr + 4) & ~1
        return ('bl', pc + imm)
    else:           # BLX: 目标 4 对齐, PC=Align(addr+4,4)
        pc = (addr + 4) & ~3
        return ('blx', pc + imm)

print("\n== 手动解码 getSign (0x817c) 与 get_app_sign_sha1 (0x7a34) 中所有 BL/BLX ==")
text_off = secs['.text']['off']
for start in (0x7a34, 0x817c):
    print(f"\n--- func @0x{start:x} ---")
    # 粗线性扫描到函数结束
    end = start + 0x500
    code = data[text_off + (start - TEXT_A): text_off + (end - TEXT_A)]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    for ins in md.disasm(code, start):
        b = ins.bytes
        if len(b) == 4 and (b[0] & 0xF8) == 0xF0:
            r = decode_bl_blx(b, ins.address)
            if r:
                kind, tgt = r
                print(f"  0x{ins.address:06x}: {b.hex()} {kind} -> 0x{tgt:06x}")
