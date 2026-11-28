#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""精确定位：.rel.plt -> GOT -> dynsym 符号名；验证 PLT 桩 0x7334+i*0xc 每个入口的真实符号。
同时 dump getSign 中 literal pool 0x82F0 周边与 .data 0x1a000 周边原始字节。"""
import struct

PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\plt_final.txt'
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
        out[nm] = {'addr': sh[3], 'off': sh[4], 'size': sh[5], 'idx': i}
    return out

secs = parse_elf(data)

def v2o(v):
    for n, s in secs.items():
        if s['addr'] <= v < s['addr'] + s['size']:
            return s['off'] + (v - s['addr'])
    return None

def rd_bytes(v, n):
    o = v2o(v)
    return data[o:o+n] if o is not None else None

def pbytes(v, n):
    b = rd_bytes(v, n)
    return b.hex(' ') if b else f'<no-seg @0x{v:06x}>'

f = open(OUT, 'w', encoding='utf-8')
def P(*a): f.write(' '.join(str(x) for x in a) + '\n')

# 1) dynsym + dynstr
dyn = secs['.dynsym']; dstr = secs['.dynstr']
dyn_data = data[dyn['off']:dyn['off']+dyn['size']]
dstr_data = data[dstr['off']:dstr['off']+dstr['size']]
syms = []
for i in range(dyn['size']//16):
    st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from('<IIIBBH', dyn_data, i*16)
    nm = dstr_data[st_name:dstr_data.index(b'\x00', st_name)].decode('utf-8', 'replace')
    syms.append({'name': nm, 'value': st_value, 'size': st_size, 'type': st_info & 0xf, 'bind': st_info >> 4, 'shndx': st_shndx})

sym_by_idx = {i: s for i, s in enumerate(syms)}

# 2) .rel.plt
relplt = secs['.rel.plt']
relp_data = data[relplt['off']:relplt['off']+relplt['size']]
P("== .rel.plt (r_offset, r_info, sym_idx, type) ==")
relocs = []
for i in range(relplt['size']//8):
    r_off, r_info = struct.unpack_from('<II', relp_data, i*8)
    sym_idx = r_info >> 8
    r_type = r_info & 0xff
    relocs.append((r_off, sym_idx, r_type))
    nm = sym_by_idx.get(sym_idx, {}).get('name', '?')
    P(f"  [{i:2d}] GOT+0x{r_off-0x19dfc:04x} @0x{r_off:06x} sym={sym_idx} type=R_ARM_{r_type} -> {nm}")

# 3) PLT 桩映射：plt 起始 0x7320？verify: .plt 段
plt = secs.get('.plt', {})
P(f"\n== .plt @0x{plt.get('addr',0):06x} size=0x{plt.get('size',0):x} ==")
# 通用 PLT 头在 0x7320，第一项从 0x7334 开始，每项 0xc
base = secs['.plt']['addr']
for i, (r_off, sym_idx, r_type) in enumerate(relocs):
    stub = base + 0x14 + i*0xc if base else 0x7334 + i*0xc
    P(f"  stub@0x{stub:06x} -> {sym_by_idx.get(sym_idx,{}).get('name','?')}")

# 4) literal pool 与 .data raw dump
P("\n== 0x82e0..0x8300 raw ==")
for v in range(0x82e0, 0x8300, 8):
    P(f"  @0x{v:06x}: {pbytes(v,8)}")
P("\n== .data 0x19ffc..0x1a080 raw ==")
for v in range(0x19ffc, 0x1a080, 8):
    P(f"  @0x{v:06x}: {pbytes(v,8)}")
P("\n== .got section 0x19dfc.. raw ==")
for v in range(0x19dfc, 0x1a000, 8):
    P(f"  @0x{v:06x}: {pbytes(v,8)}")

# 5) 验证 getSign 的 0x8194 序列：从 0x82f0 读 word
w0 = int.from_bytes(rd_bytes(0x82f0, 4), 'little')
P(f"\n== getSign literal calc ==")
P(f"word@0x82f0 = 0x{w0:08x}; add pc(0x8198) => 0x{(w0+0x8198)&0xffffffff:06x}")
tgt = (w0 + 0x8198) & 0xffffffff
b = rd_bytes(tgt, 16)
P(f"  bytes@0x{tgt:06x}: {b.hex(' ') if b else None}")
w1 = int.from_bytes(rd_bytes(tgt, 4), 'little') if b else 0
P(f"  word@target = 0x{w1:08x}; deref -> 0x{0x14b40:06x}? {w1 == 0x14b40}")
b2 = rd_bytes(w1, 41)
P(f"  str@{w1:06x} = {b2!r}")

# 6) 验证 DevID -> Y 循环中 idivmod 之前的参数语义（0x8230 add r0,sb,#1; 0x8236 mov r1,sl）
f.close()
print("done ->", OUT)