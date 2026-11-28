#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析 .plt 每条桩的 GOT 目标 -> 精确重建 桩地址->导入符号 映射（ARM 模式 12B 桩）"""
import struct
from capstone import *
from capstone.arm import *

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
PLT_A, PLT_OFF, PLT_SZ = secs['.plt']['addr'], secs['.plt']['off'], secs['.plt']['size']
GOT_A = secs['.got']['addr']
DYN = secs['.dynsym']

# dynsym names
dynstr_off, dynstr_sz = secs['.dynstr']['off'], secs['.dynstr']['size']
dynstr = data[dynstr_off:dynstr_off + dynstr_sz]
sym_names = []
for i in range(DYN['size'] // 16):
    st_name, *_ = struct.unpack_from('<IIIBBH', data, DYN['off'] + i * 16)
    sym_names.append(dynstr[st_name:dynstr.index(b'\x00', st_name)].decode('utf-8', 'replace'))

# rel.plt -> (got, sym)
rel_off, rel_sz = secs['.rel.plt']['off'], secs['.rel.plt']['size']
rel_got = []
for i in range(rel_sz // 8):
    r_offset, r_info = struct.unpack_from('<II', data, rel_off + i * 8)
    rel_got.append((r_offset, sym_names[r_info >> 8]))
got2sym = {g: s for g, s in rel_got}

# 反汇编 .plt 全程 ARM，找每桩 [ip,#imm] 的 GOT
md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
md.detail = True
code = data[PLT_OFF:PLT_OFF + PLT_SZ]
insns = list(md.disasm(code, PLT_A))
# 桩起始: 0x7334 起每 0xc；每条桩 3 条指令，第3条 ldr pc, [ip, #imm]!
plt_entries = []
for base in range(0x7334, PLT_A + PLT_SZ, 0xc):
    entry_insns = [i for i in insns if base <= i.address < base + 0xc]
    got_target = None
    for i in entry_insns:
        # ldr pc, [ip, #imm]!  => op_str 'pc, [ip, #imm]!'
        if i.mnemonic == 'ldr' and i.op_str.startswith('pc, [ip'):
            imm = int(i.op_str.split('#')[1].rstrip(']!'), 0)
            # add ip, pc, #0 (first insn): ip = pc+8
            first = [j for j in entry_insns if j.mnemonic == 'add'][0]
            ip0 = (first.address + 8) & ~3
            add2 = [j for j in entry_insns if j.mnemonic == 'add'][1] if len([j for j in entry_insns if j.mnemonic=='add'])>1 else None
            # second add: ip = ip + imm (旋转立即数，capstone 已展开 op_str)
            # 直接采用: ip 最终 = ip0 + add_imm；用 capstone 的 op_str 解析 add ip, ip, #imm
            imm_add = None
            for j in entry_insns:
                if j.mnemonic == 'add' and j.op_str.startswith('ip, ip'):
                    imm_add = int(j.op_str.split('#')[1], 0)
            if imm_add is not None:
                got_target = (ip0 + imm_add + imm) & 0xFFFFFFFF
    sym = got2sym.get(got_target)
    print(f"  plt_entry @0x{base:06x} -> got=0x{got_target:#08x} -> {sym}")
    plt_entries.append((base, got_target, sym))

print("\n== 关键函数内 blx 调用点（手动解码 Thumb BLX） ==")
TEXT_A = secs['.text']['addr']
TEXT_OFF = secs['.text']['off']

def decode_bl(code_bytes, addr):
    hw1 = code_bytes[0] | (code_bytes[1] << 8)
    hw2 = code_bytes[2] | (code_bytes[3] << 8)
    if (hw1 & 0xF800) != 0xF000 or (hw2 & 0xD000) != 0xD000:
        return None
    if ((hw2 >> 12) & 0xF) != 0xE:
        return None
    S = (hw1 >> 10) & 1; imm10 = hw1 & 0x3FF
    J1 = (hw2 >> 13) & 1; bit12 = (hw2 >> 12) & 1; J2 = (hw2 >> 11) & 1; imm11 = hw2 & 0x7FF
    I1 = (~(J1 ^ S)) & 1; I2 = (~(J2 ^ S)) & 1
    imm = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1) | 0
    if imm & (1 << 25): imm -= (1 << 26)
    if bit12:  # BL
        return ('bl', (addr + 4) + imm)
    else:      # BLX -> 4 对齐
        return ('blx', ((addr + 4) & ~3) + imm)

md2 = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md2.detail = True
for fname, fstart in [('get_app_sign_sha1', 0x7a34), ('getSign', 0x817c), ('getMD5', 0x8120), ('toHex', 0x804c), ('toBytes', 0x7f30)]:
    fcode = data[TEXT_OFF + (fstart - TEXT_A): TEXT_OFF + (fstart - TEXT_A) + 0x1000]
    print(f"\n--- {fname} @0x{fstart:x} ---")
    for ins in md2.disasm(fcode, fstart):
        b = ins.bytes
        if len(b) == 4 and (b[0] & 0xF8) == 0xF0:
            r = decode_bl(b, ins.address)
            if r:
                kind, tgt = r
                # 查 plt 映射
                sym = None
                for (base, got, s) in plt_entries:
                    if tgt == base:
                        sym = s; break
                if sym:
                    print(f"  0x{ins.address:06x}: {b.hex()} {kind} -> 0x{tgt:06x}  [PLT: {sym}]")
                else:
                    print(f"  0x{ins.address:06x}: {b.hex()} {kind} -> 0x{tgt:06x}")
