# -*- coding: utf-8 -*-
"""交叉裁决 BLX 真实目标：objdump(BFD) + keystone(若有) + 纯公式再验"""
import subprocess, struct, os

SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins\libencryptlog.so'

# 1) objdump 对 0x940-0x960 强制 THUMB 反汇编（BFD 权威）
out = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\blx_od.txt'
try:
    r = subprocess.run(['objdump','-D','-b','binary','-m','arm','-M','force-thumb',
                        '--start-address=0','--stop-address=0x2000',SO],
                       capture_output=True, text=True, timeout=60)
    open(out,'w',encoding='utf-8').write(r.stdout)
    lines = r.stdout.splitlines()
    hit = [l for l in lines if '944' in l or '948' in l or '952' in l or '940' in l or '956' in l or '95c' in l]
    print('== objdump THUMB 0x940-0x960 ==')
    for l in hit[:14]:
        print(' ', l)
except Exception as e:
    print('objdump bin-mode failed:', e)
    # 备选：直接对二进制段反汇编
    try:
        data = open(SO,'rb').read()
        open(out,'wb').write(data[0x940:0x970])
        r = subprocess.run(['objdump','-D','-b','binary','-m','arm','-M','force-thumb',out],
                           capture_output=True, text=True, timeout=60)
        print('== objdump bin-slice ==')
        for l in r.stdout.splitlines()[7:20]:
            print(' ', l)
    except Exception as e2:
        print('objdump alt failed:', e2)

# 2) keystone 交叉：blx #0x858 @0x944 应编码为?
try:
    from keystone import *
    ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    enc, cnt = ks.asm('blx #0x858', 0x944)
    print('keystone blx #0x858 @0x944 ->', bytes(enc).hex(' '), 'expect ff f7 88 ef?', bytes(enc).hex() == 'fff788ef')
    enc2, _ = ks.asm('bl #0x858', 0x944)
    print('keystone bl  #0x858 @0x944 ->', bytes(enc2).hex(' '))
    enc3, _ = ks.asm('blx #0xffffe854', 0x944)
    print('keystone blx #0xffffe854 @0x944 ->', bytes(enc3).hex(' '), 'match actual?', bytes(enc3).hex() == 'fff788ef')
except ImportError:
    print('keystone not installed - skip')

# 3) 三重公式再算（含替代位权解读）
hw = struct.unpack_from('<HH', open(SO,'rb').read(), 0x944)
hi, lo = hw
S = (hi>>10)&1; imm10H = hi & 0x3FF
J1 = (lo>>13)&1; J2 = (lo>>11)&1; imm11 = lo & 0x7FF
I1 = (~(J1^S))&1; I2 = (~(J2^S))&1
v = (S<<24)|(imm10H<<14)|(I1<<13)|(0<<12)|(I2<<11)|(imm11<<1)   # 25bit 形式
if v & (1<<24): v -= (1<<25)
print('formula-A (25bit, imm32=v): target = 0x%x + %d = 0x%x' % (0x944, v, (0x944 + v)&0xFFFFFFFF))
# 另一种：S:imm10H:I1:0:I2:imm11:0 26 位
v2 = (S<<25)|(imm10H<<15)|(I1<<14)|(0<<13)|(I2<<12)|(imm11<<1)
if v2 & (1<<25): v2 -= (1<<26)
print('formula-B (26bit, imm32=v2): target = 0x%x + %d = 0x%x' % (0x944, v2, (0x944 + v2)&0xFFFFFFFF))