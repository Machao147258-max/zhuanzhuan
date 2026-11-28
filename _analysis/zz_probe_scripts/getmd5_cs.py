# -*- coding: utf-8 -*-
"""capstone 精确反汇编 getMD5/getDevID/getSign bl 目标 + 重定位确认门禁常量。"""
import sys, struct
from elftools.elf.elffile import ELFFile
try:
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_ARM
    HAVE_CS = True
except ImportError:
    HAVE_CS = False
    print("NO_CAPSTONE")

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

def disasm_thumb(va, n):
    b = read_bytes(va, n)
    if b is None:
        return []
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    out = []
    for ins in md.disasm(b, va):
        out.append((ins.address, ins.mnemonic, ins.op_str))
    return out

def disasm_arm(va, n):
    b = read_bytes(va, n)
    if b is None:
        return []
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    out = []
    for ins in md.disasm(b, va):
        out.append((ins.address, ins.mnemonic, ins.op_str))
    return out

def fmt_dis(out, maxn=None):
    for a, m, o in out[:maxn] if maxn else out:
        print(f"  {a:08x}: {m:<8} {o}")

print("capstone:", HAVE_CS)
if not HAVE_CS:
    sys.exit(0)

print("\n===== getMD5 @0x8120 (44B) =====")
fmt_dis(disasm_thumb(0x8120, 64))

print("\n===== getDevID @0x814c =====")
fmt_dis(disasm_thumb(0x814c, 80))

print("\n===== getSign @0x817c full =====")
fmt_dis(disasm_thumb(0x817c, 380))

# bl 目标解析：手动重放
print("\n===== bl target resolution (getMD5 area) =====")
for tgt in (0x812a, 0x8134):
    b = read_bytes(tgt - 2, 4)
    if b:
        imm = struct.unpack('<I', b)[0]
        # Thumb-2 BL: half1=0xF000|S|J1|J2|imm10, half2=0xF800|imm11
        h1 = imm & 0xFFFF
        h2 = (imm >> 16) & 0xFFFF
        if (h1 & 0xF800) == 0xF000 and (h2 & 0xF800) == 0xF800:
            S = (h1 >> 10) & 1
            J1 = (h2 >> 13) & 1
            J2 = (h2 >> 11) & 1
            imm10 = h1 & 0x3FF
            imm11 = h2 & 0x7FF
            I1 = (~(J1 ^ S)) & 1
            I2 = (~(J2 ^ S)) & 1
            off = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1)
            if S: off -= (1 << 25)
            target = (tgt + 4 + off) & 0xFFFFFFFF
            print(f"  bl @{tgt:#x} -> {target:#x}")

# 重定位：找 0x19e02 对应项（GOT 条目，getSign 门禁常量指针）
print("\n===== relocations referencing 0x14b58 (sign const) / 0x19e02 =====")
for sec in elf.iter_sections():
    if sec['sh_type'] in ('SHT_REL', 'SHT_RELA'):
        for r in sec.iter_relocations():
            sym = r['r_info_sym']
            name = ""
            try:
                name = elf.get_section_by_name('.dynsym').get_symbol(sym).name
            except Exception:
                pass
            if r['r_offset'] == 0x19e02 or r['r_offset'] in (0x19e02,):
                print(f"  {sec.name}: off={r['r_offset']:#x} type={r['r_info_type']} sym={name}")
            # 列出 GOT 区重定位总数
print("---- GOT/.data.rel.ro relocation list ----")
for sec in elf.iter_sections():
    if sec['sh_type'] in ('SHT_REL', 'SHT_RELA') and ('rel.dyn' in sec.name or 'rel.plt' in sec.name):
        cnt = 0
        for r in sec.iter_relocations():
            if 0x19d00 <= r['r_offset'] <= 0x19e80:
                print(f"  {sec.name}: off={r['r_offset']:#x} type={r['r_info_type']}")
                cnt += 1
        print(f"  ({sec.name} entries in range: {cnt})")