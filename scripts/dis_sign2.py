#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""getSign + get_app_sign_sha1 完整反汇编落盘（带真实 PLT 符号）"""
import struct, io
from capstone import *

PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\sign_annot2.txt'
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
TEXT_A = secs['.text']['addr']
TEXT_OFF = secs['.text']['off']

PLT = {}
raw = [
 (0x7334,'__cxa_finalize'),(0x7340,'__cxa_atexit'),(0x734c,'JNIEnv.CallObjectMethod'),
 (0x7358,'__cxa_begin_catch'),(0x7364,'__cxa_end_catch'),(0x7370,'__gxx_personality_v0'),
 (0x737c,'__stack_chk_fail'),(0x7388,'std::terminate'),(0x7394,'getPackageName'),
 (0x73a0,'JNIEnv.NewObject'),(0x73ac,'JNIEnv.CallStaticObjectMethod'),(0x73b8,'operator new[]'),
 (0x73c4,'__android_log_print'),(0x73d0,'getDigestedBytes'),(0x73dc,'toHex'),
 (0x73e8,'get_app_sign_sha1'),(0x73f4,'strcmp'),(0x7400,'toBytes'),
 (0x740c,'getDevID'),(0x7418,'malloc'),(0x7424,'__aeabi_idivmod'),
 (0x7430,'getMD5'),(0x743c,'free'),(0x7448,'__cxa_allocate_exception'),
 (0x7454,'bad_alloc::bad_alloc'),(0x7460,'__cxa_throw'),(0x746c,'std::get_new_handler'),
 (0x7478,'operator new'),(0x7484,'operator delete'),(0x7490,'operator delete[]'),
]
for a, s in raw:
    PLT[a] = s

def decode_bl(code_bytes, addr):
    hw1 = code_bytes[0] | (code_bytes[1] << 8)
    hw2 = code_bytes[2] | (code_bytes[3] << 8)
    if (hw1 & 0xF800) != 0xF000: return None
    if (hw2 & 0xC000) != 0xC000: return None
    S = (hw1 >> 10) & 1; imm10 = hw1 & 0x3FF
    J1 = (hw2 >> 13) & 1; bit12 = (hw2 >> 12) & 1; J2 = (hw2 >> 11) & 1; imm11 = hw2 & 0x7FF
    I1 = (~(J1 ^ S)) & 1; I2 = (~(J2 ^ S)) & 1
    imm = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1)
    if imm & (1 << 25): imm -= (1 << 26)
    if bit12:
        return ('bl', (addr + 4) + imm)
    return ('blx', ((addr + 4) & ~3) + imm)

def dis_f(fname, fstart, flen):
    fcode = data[TEXT_OFF + (fstart - TEXT_A): TEXT_OFF + (fstart - TEXT_A) + flen]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    out = []
    for ins in md.disasm(fcode, fstart):
        b = ins.bytes
        tag = ''
        if len(b) == 4 and (b[0] & 0xF8) == 0xF0:
            r = decode_bl(b, ins.address)
            if r:
                kind, tgt = r
                if tgt in PLT:
                    tag = f"   ; -> PLT {PLT[tgt]}"
                elif TEXT_A <= tgt < TEXT_A + secs['.text']['size']:
                    tag = f"   ; -> text@0x{tgt:x}"
        out.append(f"0x{ins.address:06x}: {b.hex():16s} {ins.mnemonic:8s} {ins.op_str}{tag}")
    with open(OUT, 'a', encoding='utf-8') as f:
        f.write(f"\n===== {fname} @0x{fstart:x} (len 0x{flen:x}) =====\n")
        f.write('\n'.join(out) + '\n')
    print(f"{fname}: {len(out)} insns -> {OUT}")

open(OUT, 'w', encoding='utf-8').close()
dis_f('getSign', 0x817c, 0x400)
dis_f('get_app_sign_sha1', 0x7a34, 0x500)
