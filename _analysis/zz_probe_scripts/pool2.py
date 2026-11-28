# -*- coding: utf-8 -*-
"""修正版: capstone 反汇编 + PLT/GOT/rel 解析。"""
import sys, struct
from elftools.elf.elffile import ELFFile

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
_F = open(SO, 'rb')
elf = ELFFile(_F)

def va_to_file(va):
    for seg in elf.iter_segments():
        if seg['p_type'] == 'PT_LOAD':
            s, e = seg['p_vaddr'], seg['p_vaddr'] + seg['p_filesz']
            if s <= va < e:
                return seg['p_offset'] + (va - s)
    return None

def read_bytes(va, n):
    off = va_to_file(va)
    if off is None:
        return None
    _F.seek(off)
    return _F.read(n)

# 1) 段布局
print("== PT_LOAD ==")
for seg in elf.iter_segments():
    if seg['p_type'] == 'PT_LOAD':
        print(f"  vaddr {seg['p_vaddr']:#x} filesz {seg['p_filesz']:#x} off {seg['p_offset']:#x} flags {seg['p_flags']:#x}")

# 2) 重定位表：r_offset -> sym name
print("\n== relocations (r_offset near .got) ==")
dynsym = elf.get_section_by_name('.dynsym')
def sym_name(idx):
    try:
        return dynsym.get_symbol(idx).name
    except Exception:
        return f"<{idx}>"

for sec in elf.iter_sections():
    if sec['sh_type'] in ('SHT_REL', 'SHT_RELA'):
        for r in sec.iter_relocations():
            off = r['r_offset']
            if 0x19E00 <= off <= 0x19F80 or 0x12000 <= off <= 0x12100:
                print(f"  {sec.name}: off={off:#x} type={r['r_info_type']} sym={sym_name(r['r_info_sym'])}")

# 3) capstone 反汇编
try:
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM
    HAVE_CS = True
except ImportError:
    HAVE_CS = False
    print("\nNO_CAPSTONE")

if HAVE_CS:
    def dis(va, n, thumb=True):
        b = read_bytes(va, n)
        if b is None:
            print(f"  <unmapped {va:#x}>")
            return
        md = Cs(CS_ARCH_ARM, CS_MODE_THUMB if thumb else CS_MODE_ARM)
        for ins in md.disasm(b, va):
            print(f"  {ins.address:08x}: {ins.mnemonic:<9} {ins.op_str}")

    print("\n== getSign (0x817c, 384B) capstone ==")
    dis(0x817c, 384)
    print("\n== getMD5 (0x8120, 48B) capstone ==")
    dis(0x8120, 48)
    print("\n== getDevID (0x814c, 48B) capstone ==")
    dis(0x814c, 48)
    print("\n== 0x12dbc area capstone (ARM) ==")
    dis(0x12d70, 96, thumb=False)
    print("\n== 0x12dbc capstone (THUMB) ==")
    dis(0x12dbc, 64, thumb=True)

# 4) literal pool 解析：getSign 中 0x8194 ldr r1,[pc,#0x158]
print("\n== literal pool check ==")
for pc_i, imm in [(0x8194, 0x158), (0x8196, 0x30), (0x8282, 0x70), (0x8284, 0x64)]:
    addr = ((pc_i + 4) & ~3) + imm
    b = read_bytes(addr, 4)
    v = struct.unpack('<I', b)[0] if b else None
    print(f"  pc={pc_i:#x} imm={imm:#x} -> pool@{addr:#x} = {v:#x if v is not None else 'NA'}")

# 5) 直接读 0x14b58 与 0x14f60 前后字符串
print("\n== rodata strings ==")
for va, n in [(0x14b48, 64), (0x14f58, 32)]:
    b = read_bytes(va, n)
    if b:
        print(f"  {va:#x}: {b!r}")

# 6) 解析 0x82F0/0x82F4 pool 指向
val_f0 = struct.unpack('<I', read_bytes(0x82F0, 4))[0]
val_f4 = struct.unpack('<I', read_bytes(0x82F4, 4))[0]
print(f"\npool 0x82F0={val_f0:#x} -> +0x8198 = {val_f0+0x8198:#x}")
print(f"pool 0x82F4={val_f4:#x} -> +0x8288 = {val_f4+0x8288:#x}")