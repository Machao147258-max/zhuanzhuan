#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""libsignLib.so 签名算法终版还原：
1) .rel.dyn 重定位表中与 0x82F0/0x82F4 literal 相关的重定位
2) dump 0x14B40 字符串内容
3) 反汇编剩余 helper：getMD5/getDigestedBytes/toBytes/toHex/getDevID/getPackageName/getPackageVersionName/get_app_sign_sha1
   并用 .rel.plt/.dynsym 标注每个 bl/blx/ldr literal 的目标
"""
import struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_OP_IMM, CS_OP_MEM

PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
data = open(PATH, 'rb').read()

def parse_elf(d):
    e_shoff = struct.unpack_from('<I', d, 0x20)[0]
    e_shentsize = struct.unpack_from('<H', d, 0x2e)[0]
    e_shnum = struct.unpack_from('<H', d, 0x30)[0]
    e_shstrndx = struct.unpack_from('<H', d, 0x32)[0]
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        secs.append(struct.unpack_from('<IIIIIIIIII', d, off))
    shstr_off, shstr_size = secs[e_shstrndx][4], secs[e_shstrndx][5]
    shstr = d[shstr_off:shstr_off + shstr_size]
    out = {}
    for i, sh in enumerate(secs):
        nm_b = shstr[sh[0]:shstr.index(b'\x00', sh[0])]
        nm = nm_b.decode('utf-8', 'replace')
        out[nm] = {'addr': sh[3], 'off': sh[4], 'size': sh[5], 'idx': i}
    return out

secs = parse_elf(data)
def v2o(v):
    for n, s in secs.items():
        if s['addr'] <= v < s['addr'] + s['size']:
            return s['off'] + (v - s['addr'])
    return None

# dynsym / dynstr
dyn = secs['.dynsym']; dstr = secs['.dynstr']
dd = data[dyn['off']:dyn['off']+dyn['size']]
ds = data[dstr['off']:dstr['off']+dstr['size']]
syms = []
for i in range(dyn['size']//16):
    st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from('<IIIBBH', dd, i*16)
    nm = ds[st_name:ds.index(b'\x00', st_name)].decode('utf-8', 'replace')
    syms.append({'name': nm, 'value': st_value, 'size': st_size, 'shndx': st_shndx})

# rel.dyn
out = []
def P(*a): out.append(' '.join(str(x) for x in a))

P("== .rel.dyn (func 相关重定位，仅打印与本库代码 literal 相关或 ABS32 到 .text/.data) ==")
if '.rel.dyn' in secs:
    rdyn = secs['.rel.dyn']
    rd = data[rdyn['off']:rdyn['off']+rdyn['size']]
    for i in range(rdyn['size']//8):
        r_off, r_info = struct.unpack_from('<II', rd, i*8)
        sym_idx = r_info >> 8
        r_type = r_info & 0xff
        tn = syms[sym_idx]['name'] if sym_idx < len(syms) and syms[sym_idx]['name'] else f'idx{sym_idx}'
        if (0x8000 <= r_off <= 0x10000 or 0x14b00 <= r_off <= 0x15000 or r_off in (0x82f0, 0x82f4)):
            P(f"  R_ARM_{r_type} @0x{r_off:06x} sym={tn}")

# dump 0x14B40
def rd_bytes(v, n):
    o = v2o(v)
    return data[o:o+n] if o is not None else None
P("\n== str @0x14B40 ==")
b = rd_bytes(0x14b40, 80)
P(f"  {b!r}")
P("\n== str @0x14F60 (smiletozz 区) ==")
b = rd_bytes(0x14f60, 24)
P(f"  {b!r}")

# PLT 映射
plt_got = {}
if '.rel.plt' in secs:
    rp = secs['.rel.plt']
    rd = data[rp['off']:rp['off']+rp['size']]
    base = secs['.plt']['addr'] if '.plt' in secs else 0x7320
    for i in range(rp['size']//8):
        r_off, r_info = struct.unpack_from('<II', rd, i*8)
        sym_idx = r_info >> 8
        stub = base + 0x14 + i*0xc
        plt_got[stub] = syms[sym_idx]['name'] if sym_idx < len(syms) else f'idx{sym_idx}'

# 反汇编器
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True

def disasm_range(name, addr, size):
    P(f"\n{'='*70}\n{name} @0x{addr:06x} size=0x{size:x}")
    o = v2o(addr)
    if o is None:
        P("  <no mapping>")
        return
    code = data[o:o+size]
    for ins in md.disasm(code, addr):
        line = f"  0x{ins.address:06x}: {ins.mnemonic:8s} {ins.op_str}"
        # 标注 bl/blx 到 PLT
        if ins.mnemonic in ('bl', 'blx'):
            for op in ins.operands:
                if op.type == CS_OP_IMM:
                    t = op.imm & ~1
                    if t in plt_got:
                        line += f"   ; -> {plt_got[t]} (PLT)"
                    else:
                        for s in syms:
                            if s['value'] == t and s['size'] > 0:
                                line += f"   ; -> {s['name']}"
                                break
        # 标注 ldr literal 到 .data/.text 内容
        if ins.mnemonic == 'ldr' and '.w' not in ins.op_str:
            for op in ins.operands:
                if op.type == CS_OP_MEM and op.mem.base == 0 and op.mem.index == 0 and op.mem.disp:
                    ea = ((ins.address + 4) & ~3) + op.mem.disp
                    if 0x8000 <= ea <= 0x20000:
                        w = rd_bytes(ea, 4)
                        if w and len(w) == 4:
                            val = struct.unpack('<I', w)[0]
                            line += f"   ; lit@{ea:06x}=0x{val:08x}"
        P(line)

# 从 dynsym 找目标函数（包含关键名字）
wanted = ['getMD5', 'getDigestedBytes', 'toBytes', 'toHex', 'getDevID',
          'getPackageName', 'getPackageVersionName', 'get_app_sign_sha1']
seen = set()
for s in syms:
    for w in wanted:
        if w in s['name'] and s['name'] not in seen and s['size'] > 0 and s['value'] > 0x77cc:
            seen.add(s['name'])
            disasm_range(s['name'], s['value'] & ~1, s['size'])

open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\sign_all.txt', 'w', encoding='utf-8').write('\n'.join(out))
print("done, lines:", len(out))