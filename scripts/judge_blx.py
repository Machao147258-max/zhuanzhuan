# -*- coding: utf-8 -*-
"""裁决 BLX 解码矛盾：读取真实 so 0x944/0x858 处字节 + capstone 详情 + 手工公式"""
import struct
from capstone import *
from capstone.arm import ARM_OP_IMM

SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins\libencryptlog.so'
data = open(SO,'rb').read()

def peek(off, n):
    return data[off:off+n]

print('file size', hex(len(data)))
print('0x940:', peek(0x940, 0x20).hex(' '))
print('0x858:', peek(0x858, 0x10).hex(' '))
print('0x864:', peek(0x864, 0x10).hex(' '))
print('0x870:', peek(0x870, 0x10).hex(' '))

# capstone 反汇编 0x940 起真实字节（THUMB）
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
print('== THUMB disasm of 0x940+ ==')
for ins in md.disasm(peek(0x940, 0x40), 0x940):
    line = '%s %s' % (ins.mnemonic, ins.op_str)
    extra = ''
    for op in ins.operands:
        if op.type == ARM_OP_IMM:
            extra += ' imm=0x%x' % op.imm
    print('  %s: %-28s%s' % (hex(ins.address), line, extra))

# 手工公式：THUMB-2 BLX(1) 立即数
hw = struct.unpack_from('<HH', data, 0x944)
print('hw1=0x%04x hw2=0x%04x' % hw)
S  = (hw[0] >> 10) & 1
imm10H = hw[0] & 0x3FF
J1 = (hw[1] >> 13) & 1
J2 = (hw[1] >> 11) & 1
imm11 = hw[1] & 0x7FF
I1 = 1 - (J1 ^ S)
I2 = 1 - (J2 ^ S)
raw = (S << 25) | (imm10H << 15) | (I1 << 14) | (0 << 13) | (I2 << 12) | (imm11 << 1)
if raw & (1<<25):
    imm32 = raw - (1<<26)
else:
    imm32 = raw
print('S=%d imm10H=0x%x J1=%d J2=%d imm11=0x%x I1=%d I2=%d raw26=0x%x imm32=%d (0x%x)' % (
    S, imm10H, J1, J2, imm11, I1, I2, raw, imm32, imm32 & 0xFFFFFFFF))
target = (0x944 & ~3) + imm32
print('target(hand) = 0x%x' % (target & 0xFFFFFFFF))