# -*- coding: utf-8 -*-
"""最终确认: getDigestedBytes 定义位置/大小, 0x12dc0 veneer, getMD5=toHex(getDigestedBytes)。"""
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
    return b.hex(' ') if b else None

# 1) dynsym 中 getDigestedBytes / toHex / app_sing_str 的 st_value/st_size
print("== dynsym key symbols ==")
for sec in ('.dynsym', '.symtab'):
    try:
        s = elf.get_section_by_name(sec)
    except Exception:
        continue
    if not s:
        continue
    for sym in s.iter_symbols():
        n = sym.name
        if any(k in n for k in ('DigestedBytes', 'toHex', 'app_sing_str', 'getMD5', 'getDevID', 'get_app_sign_sha1', 'toBytes', 'getPackageName')):
            shndx = sym['st_shndx']
            print(f"  [{sec}] {n}: value={sym['st_value']:#x} size={sym['st_size']} bind={sym['st_info']['bind']} shndx={shndx}")

# 2) 0x12dc0 ARM veneer
print("\n== 0x12dbc area raw ==")
print(fmt(0x12d78, 96))

# 3) getMD5 完整已确认: r0=env,r1=bytes -> blx 0x73d0(getDigestedBytes) -> blx 0x73dc(toHex)
#    现在看 getDigestedBytes 实现位置（若非本文件则走 PLT 导入）
# 4) 门禁常量字符串与 app_sing_str 所在 section
print("\n== app_sing_str / sign-const sections ==")
for sec in elf.iter_sections():
    n = sec.name
    if n in ('.rodata', '.data', '.bss', '.data.rel.ro'):
        print(f"  {n}: addr={sec['sh_addr']:#x} size={sec['sh_size']:#x}")

# 5) 搜索 rodata 是否含标准 MD5 常量表 (0x67452301...)
print("\n== MD5 magic constant search in rodata (0x67452301) ==")
rodata = elf.get_section_by_name('.rodata')
if rodata:
    data = rodata.data()
    idx = data.find(struct.pack('<I', 0x67452301))
    print(f"  found at rodata+{idx:#x} (va {rodata['sh_addr']+idx:#x})" if idx >= 0 else "  not found")
    # 找 64 轮常量表 K[0..63] 特征: 0xd76aa478 0xe8c7b756 ...
    idx2 = data.find(struct.pack('<I', 0xd76aa478) + struct.pack('<I', 0xe8c7b756))
    print(f"  MD5 K-table (d76aa478 e8c7b756) found: {'YES  va='+hex(rodata['sh_addr']+idx2) if idx2>=0 else 'NO'}")

# 6) getSign 门禁: 0x8194 ldr r1,[pc,#0x158]  pool -> 0x82F0 = ?
p = read_bytes(0x82F0, 8)
print(f"\n== pool 0x82F0: {p.hex() if p else None}")
p2 = read_bytes(0x82F4, 4)
print(f"== pool 0x82F4: {p2.hex() if p2 else None}")
v2 = struct.unpack('<I', p2)[0]
# add r0,pc @0x8282: pc = 0x8282+4=0x8286 & ~3 = 0x8284? 实际 Thumb ldr literal: pool=(pc&~3)+imm
# 0x8282 ldr r0,[pc,#0x70]: pool=(0x8282+4 & ~3)=0x8284 + 0x70 = 0x82F4 -> 请见上
# add r0,pc @0x8284: r0 = v2 + (0x8284+4 & ~3=0x8288) = 0xCCD8+0x8288 = 0x14F60
print(f"  v@0x82F4={v2:#x} -> +0x8288 = {v2+0x8288:#x} (expect 0x14f60 'smiletozz')")
b9 = read_bytes(v2 + 0x8288, 16)
print(f"  bytes: {b9.hex() if b9 else None}")

# 7) 同样验证 0x8194 的 pool
p0 = read_bytes(0x82F0, 4)
v0 = struct.unpack('<I', p0)[0]
print(f"\n== v@0x82F0={v0:#x} -> +0x8198 = {v0+0x8198:#x} (expect 0x19E00-ish GOT region)")
b = read_bytes(v0 + 0x8198, 8)
print(f"  GOT bytes: {b.hex() if b else None}")