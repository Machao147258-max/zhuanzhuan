# -*- coding: utf-8 -*-
"""终极实测：Unicorn 逐指令打印执行地址+CPSR，裁决 BLX 目标（0x858 vs 0xFFFFE854）"""
from unicorn import *
from unicorn.arm_const import *

BASE = 0x0
CODE_ADDR = 0x944

code = bytes.fromhex('fff788ef')  # 仅这条 blx
# 0x858 放 ARM: mov r6,#0 ; mov pc,lr
arm_ret = bytes.fromhex('0000a0e30ef0a0e1')

mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
mu.mem_map(BASE, 0x10000)
mu.mem_write(CODE_ADDR, code)
mu.mem_write(0x858, arm_ret)

last = {'pc': None, 't': None}
def hook_code(uc, addr, size, user):
    cpsr = uc.reg_read(UC_ARM_REG_CPSR)
    t = (cpsr >> 5) & 1
    print('EXEC pc=0x%x size=%d CPSR.T=%d' % (addr, size, t))
    if addr == 0x858:
        print('  -> hit 0x858 (ARM). LR=0x%x CPSR=0x%x' % (uc.reg_read(UC_ARM_REG_LR), cpsr))
        # 返回 THUMB
        lr = uc.reg_read(UC_ARM_REG_LR)
        uc.reg_write(UC_ARM_REG_PC, lr & ~1)
        uc.reg_write(UC_ARM_REG_CPSR, (cpsr & ~(1<<5)) | ((lr & 1) << 5))
        # 在返回地址放个 bx lr 出口
        return

mu.hook_add(UC_HOOK_CODE, hook_code)

# 初始 THUMB 态：Unicorn 写 CPSR bit5 无效，必须用 start 地址 LSB=1 表达
mu.reg_write(UC_ARM_REG_LR, 0x949)

try:
    mu.emu_start(CODE_ADDR | 1, 0xFFFFFFFF, count=0)
except UcError as e:
    print('UC_ERR:', e)
    pc = mu.reg_read(UC_ARM_REG_PC)
    print('final PC=0x%x CPSR=0x%x' % (pc, mu.reg_read(UC_ARM_REG_CPSR)))