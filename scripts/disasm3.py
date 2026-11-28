#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ELF32-ARM 手动解析 + capstone Thumb 反汇编 + PLT 调用点标注（unified）"""
import struct, sys
from capstone import *
from capstone.arm import *

PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'

def parse_elf(data):
    assert data[:4] == b'\x7fELF'
    e_shoff = struct.unpack_from('<I', data, 0x20)[0]
    e_shentsize = struct.unpack_from('<H', data, 0x2e)[0]
    e_shnum = struct.unpack_from('<H', data, 0x30)[0]
    e_shstrndx = struct.unpack_from('<H', data, 0x32)[0]
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        sh = struct.unpack_from('<IIIIIIIIII', data, off)
        secs.append(sh)
    shstr_off = secs[e_shstrndx][4]
    shstr_size = secs[e_shstrndx][5]
    shstr = data[shstr_off:shstr_off + shstr_size]
    out = {}
    for i, sh in enumerate(secs):
        name = shstr[sh[0]:shstr.index(b'\x00', sh[0])].decode('utf-8', 'replace')
        out[name] = {'addr': sh[3], 'off': sh[4], 'size': sh[5], 'type': sh[1]}
    return out

data = open(PATH, 'rb').read()
secs = parse_elf(data)
for n in ('.plt', '.text', '.rodata', '.data.rel.ro', '.got', '.data', '.bss', '.rel.plt'):
    s = secs.get(n)
    if s:
        print(f"{n:12s} addr={s['addr']:#08x} off={s['off']:#08x} size={s['size']:#08x}")

# vaddr -> file offset
def v2o(v):
    for n, s in secs.items():
        if s['addr'] <= v < s['addr'] + s['size']:
            return s['off'] + (v - s['addr'])
    return None

# .rel.plt -> plt target symbol（复用 annotate 脚本的已知映射，直接内嵌关键项）
PLT = {
    0x7330: '__cxa_finalize', 0x7340: '__cxa_atexit',
    0x7350: 'JNIEnv.CallObjectMethod', 0x7360: '__cxa_begin_catch',
    0x7370: '__cxa_end_catch', 0x7380: '__gxx_personality_v0',
    0x7390: '__stack_chk_fail', 0x73a0: 'std::terminate',
    0x73b0: 'getPackageName', 0x73c0: 'JNIEnv.NewObject',
    0x73d0: 'JNIEnv.CallStaticObjectMethod', 0x73e0: 'operator new[]',
    0x73f0: '__android_log_print', 0x7400: 'getDigestedBytes',
    0x7410: 'toHex', 0x7420: 'get_app_sign_sha1', 0x7430: 'strcmp',
    0x7440: 'toBytes', 0x7450: 'getDevID', 0x7460: 'malloc',
    0x7470: '__aeabi_idivmod', 0x7480: 'getMD5', 0x7490: 'free',
    0x74a0: '__cxa_allocate_exception', 0x74d0: 'std::get_new_handler',
    0x74e0: 'operator new', 0x74f0: 'operator delete', 0x7500: 'operator delete[]',
}

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True

def disasm_range(start, end, label=''):
    print(f"\n===== {label} 0x{start:x}-0x{end:x} =====")
    off = v2o(start)
    code = data[off:off + (end - start)]
    for ins in md.disasm(code, start):
        blob = code[ins.address - start:ins.address - start + ins.size]
        txt = f"0x{ins.address:08x}: {blob.hex():24s} {ins.mnemonic:8s} {ins.op_str}"
        # BL/BLX 标注
        if ins.mnemonic in ('bl', 'blx'):
            try:
                tgt = int(ins.op_str.replace('#', ''), 0)
            except Exception:
                tgt = None
            if tgt is not None:
                # 检查是否为 PLT 桩
                sym = PLT.get(tgt)
                if sym:
                    txt += f"   ; -> PLT {sym}"
                elif 0x77cc <= tgt < 0x77cc + secs['.text']['size']:
                    txt += "   ; -> TEXT internal"
        elif ins.mnemonic == 'ldr' and ins.op_str.startswith('r') and '[pc' in ins.op_str:
            txt += "   ; LDR-LITERAL"
        print(txt)

# 1) getSign 0x817c..0x8300
disasm_range(0x817c, 0x8300, 'getSign @0x817c')