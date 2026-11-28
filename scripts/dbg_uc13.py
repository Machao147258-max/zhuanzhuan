# -*- coding: utf-8 -*-
import unicorn, unicorn.arm_const as ac

uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
BASE = 0x10000000
uc.mem_map(BASE, 0x1000, perms=7)
uc.mem_map(0x20000000, 0x100000, perms=7)
uc.mem_write(BASE, b"\xf0\xb5\x00\xbf\x00\xbf\x00\xbf\x2d\xe9\xfe\x0f" + b"\x00\xbf" * 8)
uc.reg_write(ac.UC_ARM_REG_CPSR, 0x000000F3)
uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
uc.reg_write(ac.UC_ARM_REG_LR, 0xdeadbe00)

log = []
def on_code(u, a, s, us):
    log.append((a, s, u.reg_read(ac.UC_ARM_REG_SP)))
    if len(log) >= 8:
        u.emu_stop()
uc.hook_add(unicorn.UC_HOOK_CODE, on_code)

try:
    uc.emu_start(BASE, 0, count=0)
except unicorn.UcError as e:
    print("UC_ERR", e)
for a, s, sp in log:
    print("  0x%x size=%d sp=0x%x" % (a, s, sp))
print("final pc=0x%x sp=0x%x" % (uc.reg_read(ac.UC_ARM_REG_PC), uc.reg_read(ac.UC_ARM_REG_SP)))
print("mem@0x20007ff0", uc.mem_read(0x20007FF0, 16).hex())
