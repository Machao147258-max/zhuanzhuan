# -*- coding: utf-8 -*-
"""实测 THUMB-2 blx #0x858 的 LR 语义 + Unicorn 三种返回方式是否恢复 THUMB
0x944: ff f7 88 ef  = THUMB-2 BLX(1) 立即数 -> blx #0x858 (偶数目标, 切 ARM 态)
0x948: 04 46        = mov r4, r0 (THUMB)
"""
from unicorn import *
from unicorn.arm_const import *

BASE = 0x0
CODE = bytearray(0x1000)
# 0x944: blx 0x858 (THUMB-2, 半字序 little-endian: ff f7 88 ef)
CODE[0x944:0x948] = bytes([0xff,0xf7,0x88,0xef])
# 0x948: mov r4, r0
CODE[0x948:0x94a] = bytes([0x04,0x46])
# 0x94a: mov r5, r1
CODE[0x94a:0x94c] = bytes([0x0c,0x46])
# 0x94c: bx lr (THUMB bx)
CODE[0x94c:0x94e] = bytes([0x70,0x47])

results = {}

def make_emu(mode):
    uc = Uc(UC_ARCH_ARM, mode)
    uc.mem_map(BASE, 0x1000)
    uc.mem_write(BASE, bytes(CODE))
    return uc

def run_test(name, ret_mode):
    """ret_mode: 'cpsr_pc' | 'pc_odd' | 'pc_even_cpsr_first'"""
    uc = make_emu(UC_MODE_THUMB)
    hits = []
    def hook_code(uc, addr, size, user):
        hits.append(addr)
        if addr == 0x858:
            lr = uc.reg_read(UC_ARM_REG_LR)
            results[name+'_lr'] = lr
            if ret_mode == 'cpsr_pc':
                cpsr = uc.reg_read(UC_ARM_REG_CPSR) | (1<<5)
                uc.reg_write(UC_ARM_REG_CPSR, cpsr)
                uc.reg_write(UC_ARM_REG_PC, lr & ~1)
            elif ret_mode == 'pc_odd':
                # 直接写全值 PC=lr (lr bit0=1 -> Unicorn 是否自动 THUMB?)
                uc.reg_write(UC_ARM_REG_PC, lr)
            elif ret_mode == 'pc_even_cpsr_first':
                cpsr = uc.reg_read(UC_ARM_REG_CPSR) | (1<<5)
                uc.reg_write(UC_ARM_REG_CPSR, cpsr)
                uc.reg_write(UC_ARM_REG_PC, lr & ~1)
    try:
        uc.hook_add(UC_HOOK_CODE, hook_code)
        uc.reg_write(UC_ARM_REG_PC, 0x944)
        uc.reg_write(UC_ARM_REG_LR, 0xDEAD)
        uc.reg_write(UC_ARM_REG_R0, 0x1234)
        uc.reg_write(UC_ARM_REG_R1, 0x5678)
        uc.emu_start(0x944, 0x9FF)
        results[name+'_ok'] = 'FINISH'
        # 查看 r4/r5 是否被 THUMB 指令设置
        results[name+'_r4'] = uc.reg_read(UC_ARM_REG_R4)
        results[name+'_r5'] = uc.reg_read(UC_ARM_REG_R5)
    except UcError as e:
        results[name+'_ok'] = 'ERR %s' % e
    results[name+'_hits'] = [hex(a) for a in hits[:20]]

for m in ['cpsr_pc','pc_odd','pc_even_cpsr_first']:
    run_test(m, m)

for k in sorted(results):
    print(k, '=', results[k])
