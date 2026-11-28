# -*- coding: utf-8 -*-
"""解析 getDigestedBytes/toHex 引用的 Java 方法名与类名 (pool 相对地址 -> rodata)。"""
import struct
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

def cstr(va, maxn=64):
    b = read_bytes(va, maxn)
    if not b:
        return None
    z = b.find(b'\x00')
    if z < 0:
        z = len(b)
    try:
        return b[:z].decode('utf-8')
    except Exception:
        try:
            return b[:z].decode('latin1')
        except Exception:
            return b[:z].hex()

# getDigestedBytes 0x7FA8 pool 引用
print("== getDigestedBytes pool strings ==")
refs = {
  '0x8034': 0x7fba,  # add r1,pc @0x7fba -> pc base (0x7fba+4)&~3=0x7fbc
  '0x8038': 0x7fce,
  '0x803c': 0x7fd0,
  '0x8040': 0x7fe0,
  '0x8044': 0x8000,
  '0x8048': 0x8002,
}
for pool, add_instr in refs.items():
    v = struct.unpack('<I', read_bytes(int(pool, 16), 4))[0]
    base = (add_instr + 4) & ~3
    tgt = (v + base) & 0xFFFFFFFF
    print(f"  pool {pool} = {v:#x} -> +{base:#x} = {tgt:#x} : {cstr(tgt)!r}")

print("\n== toHex 0x804C pool strings ==")
refs2 = {
  '0x8104': 0x805e,  # add r1,pc @0x805e (pc base 0x8060)
  '0x8108': 0x8072,
  '0x810c': 0x8074,
  '0x8110': 0x8090,
  '0x8114': 0x80a2,
  '0x8118': 0x80a8,
  '0x811c': 0x80b8,
}
for pool, add_instr in refs2.items():
    v = struct.unpack('<I', read_bytes(int(pool, 16), 4))[0]
    base = (add_instr + 4) & ~3
    tgt = (v + base) & 0xFFFFFFFF
    print(f"  pool {pool} = {v:#x} -> +{base:#x} = {tgt:#x} : {cstr(tgt)!r}")

# get_app_sign_sha1 0x7a34 的引用类名/方法
print("\n== get_app_sign_sha1 (0x7a34) pool strings ==")
raw = read_bytes(0x7a34, 1160)
for i in range(0, len(raw) - 4, 2):
    h = struct.unpack_from('<H', raw, i)[0]
    if (h & 0xF800) == 0x4800:
        rd = (h >> 8) & 7
        imm = (h & 0xFF) * 4
        pc = 0x7a34 + i
        tgt = ((pc + 4) & ~3) + imm
        if tgt - 0x7a34 > 1100:  # pool 在函数尾
            b = read_bytes(tgt, 4)
            if b:
                val = struct.unpack('<I', b)[0]
                base = (pc + 4) & ~3
                real = (val + base) & 0xFFFFFFFF
                s = cstr(real)
                if s and all(c.isprintable() for c in s):
                    print(f"  {pc:#x} ldr r{rd} pool {tgt:#x}={val:#x} -> {real:#x}: {s!r}")