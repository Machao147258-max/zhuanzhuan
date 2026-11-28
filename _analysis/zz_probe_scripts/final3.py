# -*- coding: utf-8 -*-
"""getDigestedBytes 0x7FA8 / toHex 0x804C (去掉 Thumb 位) + rodata 常量确认。"""
import struct
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB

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

def dis(va, n, label):
    print(f"\n== {label} {va:#x} ({n}B) ==")
    b = read_bytes(va, n)
    if not b:
        print("  <unmapped>")
        return
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    for ins in md.disasm(b, va):
        print(f"  {ins.address:08x}: {ins.mnemonic:<9} {ins.op_str}")

dis(0x7FA8, 164, "getDigestedBytes (from 0x7FA8)")
dis(0x804C, 212, "toHex (from 0x804C)")

print("\n== rodata app_sing_str target ==")
b = read_bytes(0x14B40, 96)
print(f"  0x14B40: {b!r}" if b else "unmapped")
b2 = read_bytes(0x14B58, 64)
print(f"  0x14B58: {b2!r}" if b2 else "unmapped")

# getDigestedBytes 中引用的字符串（GetStaticMethodID 参数）
print("\n== scan rodata for MD5/messageDigest/hex strings in 0x7FA8-0x804C range literal pools ==")
raw = read_bytes(0x7FA8, 164)
# 找 pc-relative pool 引用: ldr Rd,[pc,#imm] 的 IMM -> 池地址
pool_refs = []
for i in range(0, len(raw) - 4, 2):
    h = struct.unpack_from('<H', raw, i)[0]
    if (h & 0xF800) == 0x4800:  # ldr Rd, [pc, #imm8*4]
        rd = (h >> 8) & 7
        imm = (h & 0xFF) * 4
        pc = 0x7FA8 + i
        tgt = ((pc + 4) & ~3) + imm
        pool_refs.append((pc, rd, tgt))
for pc, rd, tgt in pool_refs:
    v = read_bytes(tgt, 4)
    if v:
        val = struct.unpack('<I', v)[0]
        real = ((tgt & ~3))  # 池内可能又是相对
        print(f"  {pc:#x}: ldr r{rd},[pc] -> pool {tgt:#x} = {val:#x}")
        # 尝试作为字符串
        s = read_bytes(val, 40)
        if s and all(32 <= c < 127 for c in s[:12]):
            print(f"    as string: {s.split(chr(0))[0]!r}")
        # 或者相对池值?
        rv = (val + ((pc + 4) & ~3)) & 0xFFFFFFFF
        s2 = read_bytes(val, 12)
        if s2 and all(32 <= c < 127 for c in s2[:8]):
            pass
        s3 = read_bytes(rv, 40)
        if s3 and all(32 <= c < 127 for c in s3[:12]):
            print(f"    poolrel: {s3.split(chr(0))[0]!r}")