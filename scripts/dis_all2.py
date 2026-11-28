#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修正 decode_bl + 完整带符号反汇编关键函数"""
import struct
from capstone import *
from capstone.arm import *

PATH = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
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
PLT_A = secs['.plt']['addr']
TEXT_A = secs['.text']['addr']
TEXT_OFF = secs['.text']['off']

# 桩映射: addr -> 简化符号名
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
 (0x749c,'posix_memalign'),(0x74a8,'operator new(align)'),(0x74b4,'operator new[](align)'),
 (0x74c0,'operator delete(align)'),(0x74cc,'operator delete[](align)'),(0x74d8,'abort'),
 (0x74e4,'__aeabi_memclr8'),(0x74f0,'__cxa_call_unexpected'),(0x74fc,'__aeabi_memclr'),
 (0x7508,'__cxa_get_globals'),(0x7514,'std::get_unexpected'),(0x7520,'std::get_terminate'),
 (0x752c,'__cxa_decrement_exception_refcount'),(0x7538,'__cxa_get_globals_fast'),
 (0x7544,'__cxa_free_exception'),(0x7550,'__cxa_allocate_dependent_exception'),
 (0x755c,'__cxa_uncaught_exceptions'),(0x7568,'pthread_setspecific'),(0x7574,'pthread_once'),
 (0x7580,'pthread_getspecific'),(0x758c,'pthread_key_create'),
 (0x7598,'__isOurExceptionClass'),(0x75a4,'__cxa_begin_cleanup'),(0x75b0,'__getExceptionClass'),
 (0x75bc,'bad_exception::~bad_exception'),(0x75c8,'__cxa_rethrow'),(0x75d4,'pthread_mutex_lock'),
 (0x75e0,'calloc'),(0x75ec,'pthread_mutex_unlock'),(0x75f8,'exception::~exception'),
 (0x7604,'bad_alloc::~bad_alloc'),(0x7610,'bad_alloc::what'),(0x761c,'bad_array_new_length::~'),
 (0x7628,'bad_array_new_length::what'),(0x7634,'exception::~exception'),(0x7640,'exception::what'),
 (0x764c,'bad_exception::~bad_exception'),(0x7658,'bad_exception::what'),(0x7664,'vfprintf'),
 (0x7670,'fputc'),(0x767c,'vasprintf'),(0x7688,'__assert2'),(0x7694,'__cxa_demangle'),
 (0x76a0,'strlen'),(0x76ac,'realloc'),(0x76b8,'__aeabi_memmove4'),(0x76c4,'__aeabi_memmove'),
 (0x76d0,'islower'),(0x76dc,'__aeabi_memcpy4'),(0x76e8,'isxdigit'),(0x76f4,'snprintf'),
 (0x7700,'type_info::~type_info'),(0x770c,'__dynamic_cast'),(0x7718,'__cxa_pure_virtual'),
 (0x7724,'bad_cast::~bad_cast'),(0x7730,'bad_cast::~bad_cast'),(0x773c,'bad_cast::what'),
 (0x7748,'bad_typeid::~bad_typeid'),(0x7754,'bad_typeid::~bad_typeid'),(0x7760,'bad_typeid::what'),
 (0x776c,'type_info::~type_info'),(0x7778,'fprintf'),(0x7784,'fflush'),(0x7790,'__aeabi_memcpy'),
 (0x779c,'dladdr'),(0x77a8,'__gnu_Unwind_Find_exidx'),(0x77b4,'__aeabi_idiv0'),(0x77c0,'raise'),
]
for a, s in raw:
    PLT[a] = s

def decode_bl(code_bytes, addr):
    hw1 = code_bytes[0] | (code_bytes[1] << 8)
    hw2 = code_bytes[2] | (code_bytes[3] << 8)
    if (hw1 & 0xF800) != 0xF000: return None
    if (hw2 & 0xC000) != 0xC000: return None   # bit15=1,bit14=1
    S = (hw1 >> 10) & 1; imm10 = hw1 & 0x3FF
    J1 = (hw2 >> 13) & 1; bit12 = (hw2 >> 12) & 1; J2 = (hw2 >> 11) & 1; imm11 = hw2 & 0x7FF
    I1 = (~(J1 ^ S)) & 1; I2 = (~(J2 ^ S)) & 1
    imm = (S << 24) | (I1 << 23) | (I2 << 22) | (imm10 << 12) | (imm11 << 1)
    if imm & (1 << 25): imm -= (1 << 26)
    if bit12:  # BL (目标 bit0=0)
        return ('bl', (addr + 4) + imm)
    return ('blx', ((addr + 4) & ~3) + imm)

def dis_f(fname, fstart, flen=0x900):
    fcode = data[TEXT_OFF + (fstart - TEXT_A): TEXT_OFF + (fstart - TEXT_A) + flen]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    print(f"\n===== {fname} @0x{fstart:x} =====")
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
                else:
                    tag = f"   ; -> 0x{tgt:x}"
        print(f"  0x{ins.address:06x}: {b.hex():16s} {ins.mnemonic:8s} {ins.op_str}{tag}")

for f, a in [('getSign', 0x817c), ('get_app_sign_sha1', 0x7a34), ('getMD5', 0x8120),
             ('toHex', 0x804c), ('toBytes', 0x7f30), ('getDigestedBytes', 0x7fa8),
             ('getDevID impl?', 0x7810), ('getPackageName impl', 0x78dc), ('getPackageVersionName', 0x78dc)]:
    try:
        dis_f(f, a)
    except Exception as e:
        print(f"ERR {f}: {e}")
