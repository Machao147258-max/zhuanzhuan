# -*- coding: utf-8 -*-
"""解析: PLT 0x73d0/0x73dc 目标符号; literal pool 0x82ee-0x8330; 0x12dbc 代码; 门禁常量确认。"""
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

def fmt(va, n):
    b = read_bytes(va, n)
    return b.hex(' ') if b is not None else f"<unmapped {va:#x}>"

def sym_at_addr(addr):
    """在 .dynsym / .symtab 查找最接近的符号名"""
    for secname in ('.dynsym', '.symtab'):
        try:
            sec = elf.get_section_by_name(secname)
        except Exception:
            continue
        if not sec:
            continue
        best = None
        for s in sec.iter_symbols():
            if s['st_value'] and s['st_value'] <= addr < s['st_value'] + max(s['st_size'], 8):
                best = s.name
                break
        if best:
            return best, secname
    return None, None

def resolve_plt_stub(stub_va):
    """ARM 模式 PLT stub: add ip,pc,#imm12 (e24fc000|imm); ldr pc,[ip,#imm]! (e5bcF000|imm)"""
    b = read_bytes(stub_va, 12)
    if b is None:
        return None
    w0, w1, w2 = struct.unpack_from('<III', b, 0)
    if (w0 & 0x0FFFFFF0) == 0x024FC000:  # add ip, pc, #imm
        imm = w0 & 0xFFF
        ip = (stub_va + 8 + imm) & 0xFFFFFFFF
        if (w1 & 0x0FF00000) == 0x05BC0000:  # ldr pc, [ip, #imm]!
            off = w1 & 0xFFF
            got = (ip + off) & 0xFFFFFFFF
            val = struct.unpack('<I', read_bytes(got, 4))[0] if read_bytes(got, 4) else None
            name, secn = sym_at_addr(val) if val else (None, None)
            return {'got': got, 'val': val, 'name': name, 'sec': secn, 'w': (w0, w1, w2)}
    return None

print("== PLT stubs 0x73d0 / 0x73dc (与对照 0x73e8/0x73f4/0x7400/0x740c/0x7418/0x7424/0x7430/0x743c) ==")
for sv in (0x73d0, 0x73dc, 0x73e8, 0x73f4, 0x7400, 0x740c, 0x7418, 0x7424, 0x7430, 0x743c, 0x734c, 0x7394):
    r = resolve_plt_stub(sv)
    print(f"  stub {sv:#x}: {r}")

print("\n== raw PLT 0x73c0-0x73f0 ==")
print(fmt(0x73c0, 0x40))

print("\n== getSign literal pool 0x82ee-0x8330 ==")
print(fmt(0x82ee, 0x44))

# 手动解 0x8194 ldr r1,[pc,#0x158]: addr = align4(0x8194+4)=0x8198 + 0x158 = 0x82F0
pool_va = (0x8194 + 4) & ~3 + 0x158
print(f"\n0x8194 ldr r1,[pc,#0x158] -> pool@{pool_va:#x} = {read_bytes(pool_va,4).hex() if read_bytes(pool_va,4) else 'NA'}")
v = struct.unpack('<I', read_bytes(pool_va, 4))[0]
# add r1, pc @0x8196: r1 = v + align4(0x8196+4)=0x8198
r1 = (v + 0x8198) & 0xFFFFFFFF
print(f"add r1,pc -> r1 = {r1:#x}")
b = read_bytes(r1, 8)
print(f"  *r1 = {b.hex() if b else 'NA'} (GOT entry)")
if b:
    g = struct.unpack('<I', b)[0]
    print(f"  [r1] = {g:#x}")
    b2 = read_bytes(g, 48)
    print(f"  **[r1] bytes = {b2.hex() if b2 else 'NA'}")
    if b2:
        s = b2.split(b'\x00')[0]
        try:
            print(f"  string: {s.decode('ascii')}")
        except Exception:
            pass

# 手动解 0x8282 ldr r0,[pc,#0x70]: addr = align4(0x8282+4)=0x8284 + 0x70 = 0x82F4
pool2 = (0x8282 + 4) & ~3 + 0x70
print(f"\n0x8282 ldr r0,[pc,#0x70] -> pool@{pool2:#x} = {read_bytes(pool2,4).hex() if read_bytes(pool2,4) else 'NA'}")
v2 = struct.unpack('<I', read_bytes(pool2, 4))[0]
r0 = (v2 + ((0x8284 + 4) & ~3)) & 0xFFFFFFFF
print(f"add r0,pc -> r0 = {r0:#x}")
b9 = read_bytes(r0, 16)
print(f"  9-byte suffix bytes: {b9.hex() if b9 else 'NA'}")
if b9:
    print(f"  as repr: {repr(b9)}")

print("\n== 0x12dbc code (getDevID tail target) ==")
print(fmt(0x12dbc, 64))
print("  at 0x12dbc, need capstone view later")

print("\n== segments layout ==")
for seg in elf.iter_segments():
    if seg['p_type'] == 'PT_LOAD':
        print(f"  {seg['p_vaddr']:#x}-{seg['p_vaddr']+seg['p_filesz']:#x} flags={seg['p_flags']:#x} off={seg['p_offset']:#x}")