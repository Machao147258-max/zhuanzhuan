# -*- coding: utf-8 -*-
"""验证 0x944 处指令真实语义 + 回读内存字节"""
from capstone import *
from capstone.arm import ARM_OP_IMM
from unicorn import *
from unicorn.arm_const import *

# 1) capstone 反汇编 0x944 字节
b = bytes([0xff,0xf7,0x88,0xef])
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
for ins in md.disasm(b, 0x944):
    print('capstone:', hex(ins.address), ins.mnemonic, ins.op_str)
    for op in ins.operands:
        print('  op:', op.type, hex(op.imm) if op.type==ARM_OP_IMM else op.type)

# 2) 多指令序列验证：直接放 0x858 处代码，确认是否跳达
BASE = 0x0
CODE = bytearray(0x1000)
CODE[0x944:0x948] = bytes([0xff,0xf7,0x88,0xef])
# 0x948 处放回填指示
CODE[0x948:0x94a] = bytes([0x04,0x46])   # mov r4,r0
CODE[0x94a:0x94c] = bytes([0x0c,0x46])   # mov r5,r1
CODE[0x94c:0x94e] = bytes([0x70,0x47])   # bx lr
# 0x858 处放 ARM 态 nop 链（ldr r6,=0xCAFE; bx lr）—— ARM 态指令
CODE[0x858:0x85c] = bytes([0x00,0x00,0xa0,0xe3])  # mov r6, #0   (ARM)
CODE[0x85c:0x860] = bytes([0x0e,0xf0,0xa0,0xe1])  # mov pc, lr   (ARM)

uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
uc.mem_map(BASE, 0x1000)
uc.mem_write(BASE, bytes(CODE))
hits=[]
def hook(uc, addr, size, user):
    hits.append(addr)
uc.hook_add(UC_HOOK_CODE, hook)
uc.reg_write(UC_ARM_REG_PC, 0x944)
uc.reg_write(UC_ARM_REG_LR, 0xDEAD)
try:
    uc.emu_start(0x944, 0x9FF)
    print('FINISH')
except UcError as e:
    print('ERR', e)
print('hits:', [hex(a) for a in hits[:30]])
# 回读 0x944 与 0x858 处字节
print('mem 0x944:', uc.mem_read(0x944, 4).hex())
print('mem 0x858:', uc.mem_read(0x858, 8).hex())
print('R6 =', hex(uc.reg_read(UC_ARM_REG_R6)))