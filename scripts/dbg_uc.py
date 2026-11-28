# -*- coding: utf-8 -*-
"""裸 unicorn 验证 Thumb-2 32bit 指令执行"""
import unicorn, unicorn.arm_const as ac

CODE = bytes.fromhex("f0b503af2de9fe0f6ab10e46194615460446fff72ce930b1")
BASE = 0x10000000
STACK = 0x20000000

uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
uc.mem_map(BASE, 0x1000)
uc.mem_write(BASE, CODE)
uc.mem_map(STACK, 0x10000)
uc.reg_write(ac.UC_ARM_REG_SP, STACK + 0x8000)
uc.reg_write(ac.UC_ARM_REG_R0, 0x40000000)
uc.reg_write(ac.UC_ARM_REG_R1, 0x7777)
uc.reg_write(ac.UC_ARM_REG_R2, 0x8888)
uc.reg_write(ac.UC_ARM_REG_R3, 0x9999)
uc.reg_write(ac.UC_ARM_REG_CPSR, 0x400001f3)  # T=1
print("mode =", uc.query(unicorn.UC_QUERY_MODE), "cpsr=0x%x" % uc.reg_read(ac.UC_ARM_REG_CPSR))

cnt = [0]
def hook(uc, addr, size, user):
    cnt[0] += 1
    pc = uc.reg_read(ac.UC_ARM_REG_PC)
    print("  [%02d] at 0x%x size=%d pc=0x%x sp=0x%x" % (cnt[0], addr, size, pc, uc.reg_read(ac.UC_ARM_REG_SP)))
uc.hook_add(unicorn.UC_HOOK_CODE, hook)
try:
    uc.emu_start(BASE, BASE + len(CODE), count=20)
    print("OK pc=0x%x" % uc.reg_read(ac.UC_ARM_REG_PC))
except unicorn.UcError as e:
    print("UC_ERR", e, "pc=0x%x" % uc.reg_read(ac.UC_ARM_REG_PC))
