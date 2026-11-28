#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证 getSign literal pool + .data 指针 + smiletozz；反汇编 toBytes/getMD5/toHex/getDigestedBytes/getDevID"""
import struct
from capstone import *

PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\sign_annot3.txt'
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
TEXT_A = secs['.text']['addr']; TEXT_OFF = secs['.text']['off']

def v2o(v):
    for n, s in secs.items():
        if s['addr'] <= v < s['addr'] + s['size']:
            return s['off'] + (v - s['addr'])
    return None

def rd_word(v):
    o = v2o(v)
    return struct.unpack_from('<I', data, o)[0] if o is not None else None

def rd_bytes(v, n):
    o = v2o(v)
    return data[o:o+n] if o is not None else None

out = open(OUT, 'w', encoding='utf-8')
def P(*a):
    out.write(' '.join(str(x) for x in a) + '\n')

P("== literal pool 验证 ==")
# getSign: 0x8194 ldr r1,[pc,#0x158] -> PC=0x8198 -> addr 0x82F0
lit1 = rd_word(0x82F0)
P(f"lit@0x82f0 = 0x{lit1:08x}; add r1,pc(0x8198) -> 0x{(lit1+0x8198)&0xffffffff:08x}")
t1 = (lit1 + 0x8198) & 0xffffffff
w1 = rd_word(t1)
P(f"  [t1]=0x{w1:08x}")
if w1 is not None:
    w2 = rd_word(w1)
    P(f"  [w1]=0x{w2:08x} ; ascii: {rd_bytes(w2, 64) if w2 is not None else None}")

# 0x8282 ldr r0,[pc,#0x70] -> PC=0x8284 -> 0x82F4 ; add r0,pc(0x8288)
lit2 = rd_word(0x82F4)
P(f"lit@0x82f4 = 0x{lit2:08x}; add r0,pc(0x8288) -> 0x{(lit2+0x8288)&0xffffffff:08x}")
t2 = (lit2 + 0x8288) & 0xffffffff
b2 = rd_bytes(t2, 16)
P(f"  tail9 @0x{t2:06x}: {b2!r}  (len {len(b2) if b2 else 0})")

P("")
P("== .data 段 ==")
d = secs['.data']
for v in range(d['addr'], d['addr'] + d['size'], 4):
    w = rd_word(v)
    P(f"  .data+0x{v-d['addr']:03x} @0x{v:06x} = 0x{w:08x}")

P("")
P("== .rodata 关键常量 ==")
for v, l in [(0x14b40, 42), (0x14f60, 12), (0x16068, 18), (0x14e97, 6), (0x14dec, 8)]:
    P(f"  @0x{v:06x}: {rd_bytes(v, l)!r}")

P("")
P("== .data.rel.ro 指针表（0x1875c 起 64 项） ==")
drr = secs['.data.rel.ro']
for i in range(0, min(64, drr['size']//4)):
    v = drr['addr'] + i*4
    w = rd_word(v)
    if w and 0x14b40 <= w < 0x1a000:
        P(f"  drr+0x{i*4:03x} @0x{v:06x} = 0x{w:06x}")

# ============ 反汇编导出函数 ============
PLT = {
 0x734c:'JNIEnv.CallObjectMethod',0x73a0:'JNIEnv.NewObject',0x73ac:'JNIEnv.CallStaticObjectMethod',
 0x73b8:'operator new[]',0x73c4:'__android_log_print',0x73d0:'getDigestedBytes',0x73dc:'toHex',
 0x73e8:'get_app_sign_sha1',0x73f4:'strcmp',0x7400:'toBytes',0x740c:'getDevID',0x7418:'malloc',
 0x7424:'__aeabi_idivmod',0x7430:'getMD5',0x743c:'free',0x7394:'getPackageName',
}

def decode_bl(code_bytes, addr):
    hw1 = code_bytes[0] | (code_bytes[1] << 8)
    hw2 = code_bytes[2] | (code_bytes[3] << 8)
    if (hw1 & 0xF800) != 0xF000 or (hw2 & 0xC000) != 0xC000: return None
    S = (hw1 >> 10) & 1; imm10 = hw1 & 0x3FF
    J1 = (hw2 >> 13) & 1; bit12 = (hw2 >> 12) & 1; J2 = (hw2 >> 11) & 1; imm11 = hw2 & 0x7FF
    I1 = (~(J1 ^ S)) & 1; I2 = (~(J2 ^ S)) & 1
    imm = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1)
    if imm & (1 << 25): imm -= (1 << 26)
    if bit12: return ('bl', (addr + 4) + imm)
    return ('blx', ((addr + 4) & ~3) + imm)

def dis_f(fname, fstart, flen):
    fcode = data[TEXT_OFF + (fstart - TEXT_A): TEXT_OFF + (fstart - TEXT_A) + flen]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    P(f"\n===== {fname} @0x{fstart:x} =====")
    for ins in md.disasm(fcode, fstart):
        b = ins.bytes
        tag = ''
        if len(b) == 4 and (b[0] & 0xF8) == 0xF0:
            r = decode_bl(b, ins.address)
            if r:
                kind, tgt = r
                if tgt in PLT: tag = f"   ; -> PLT {PLT[tgt]}"
                elif TEXT_A <= tgt < TEXT_A + secs['.text']['size']: tag = f"   ; -> text@0x{tgt:x}"
        P(f"0x{ins.address:06x}: {b.hex():16s} {ins.mnemonic:8s} {ins.op_str}{tag}")

# 先定位各导出实现地址（dynsym）
dyn_off, dyn_sz = secs['.dynsym']['off'], secs['.dynsym']['size']
dstr_off, dstr_sz = secs['.dynstr']['off'], secs['.dynstr']['size']
dstr = data[dstr_off:dstr_off+dstr_sz]
P("\n== dynsym 导出（value!=0 且 st_shndx 非 0） ==")
want = {'toBytes','getMD5','toHex','getDigestedBytes','getDevID','getPackageName','get_app_sign_sha1','getSign','getPackageVersionName'}
for i in range(dyn_sz // 16):
    st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from('<IIIBBH', data, dyn_off + i*16)
    nm = dstr[st_name:dstr.index(b'\x00', st_name)].decode('utf-8', 'replace')
    if (st_info & 0xf) == 2 and st_value:
        if any(w in nm for w in want):
            P(f"  {nm} @0x{st_value:06x} size=0x{st_size:x}")

dis_f('toBytes', 0x7f30, 0x78)
dis_f('getDigestedBytes', 0x7fa8, 0x70)
dis_f('toHex', 0x804c, 0x60)
dis_f('getMD5', 0x8120, 0x50)
out.close()
print("done ->", OUT)
