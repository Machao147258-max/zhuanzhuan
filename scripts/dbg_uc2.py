# -*- coding: utf-8 -*-
"""探测 unicorn 对若干 Thumb-2 32bit 编码的支持"""
import unicorn, unicorn.arm_const as ac

TESTS = [
    ("push.w {r1-r11}", "2de9fe0f"),
    ("push.w {r4-r11,lr}", "2de94ff0"),
    ("mov.w r1,r3", "4ff0"),
    ("add.w r7,sp,#0xc", "aff10307"),
    ("nop(16)", "00bf"),
    ("blx (16)", "00f0"),
    ("ldr r1,[pc,#0x158]", "9f4d"),
]

print("unicorn", unicorn.__version__)
for name, hx in TESTS:
    code = bytes.fromhex(hx)
    for mode in (unicorn.UC_MODE_THUMB, unicorn.UC_MODE_ARM):
        uc = unicorn.Uc(unicorn.UC_ARCH_ARM, mode)
        BASE = 0x10000000
        uc.mem_map(BASE, 0x1000)
        uc.mem_write(BASE, code + b"\x00" * 8)
        uc.mem_map(0x20000000, 0x10000)
        uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
        if mode == unicorn.UC_MODE_THUMB:
            uc.reg_write(ac.UC_ARM_REG_CPSR, 0x400001f3)
        try:
            uc.emu_start(BASE, BASE + len(code), count=1)
            print("  %-24s %-6s OK" % (name, "THUMB" if mode == unicorn.UC_MODE_THUMB else "ARM"))
        except unicorn.UcError as e:
            print("  %-24s %-6s FAIL %s" % (name, "THUMB" if mode == unicorn.UC_MODE_THUMB else "ARM", e))
