# -*- coding: utf-8 -*-
"""CPU 型号对 push.w {r1-r11} 的影响"""
import unicorn, unicorn.arm_const as ac

print("unicorn", unicorn.__version__)
code = b"\x2d\xe9\xfe\x0f"
models = []
for name in ("UC_CPU_ARM_CORTEX_A15", "UC_CPU_ARM_CORTEX_A9", "UC_CPU_ARM_CORTEX_A7",
             "UC_CPU_ARM_ANY", "UC_CPU_ARM_926", "UC_CPU_ARM_1176"):
    v = getattr(ac, name, None)
    if v is not None:
        models.append((name.replace("UC_CPU_ARM_", ""), v))
print("available:", [m[0] for m in models], "has ctl_set:", hasattr(unicorn.Uc, "ctl_set_cpu_model"))

for name, model in models:
    uc = unicorn.Uc(unicorn.UC_ARCH_ARM, unicorn.UC_MODE_THUMB)
    try:
        uc.ctl_set_cpu_model(model)
    except Exception as e:
        print("%-8s set failed: %s" % (name, e)); continue
    BASE = 0x10000000
    uc.mem_map(BASE, 0x1000, perms=7)
    uc.mem_map(0x20000000, 0x100000, perms=7)
    uc.mem_write(BASE, code + b"\x00\xbf" * 8)
    uc.reg_write(ac.UC_ARM_REG_SP, 0x20008000)
    uc.reg_write(ac.UC_ARM_REG_CPSR, 0x400001f3)
    try:
        uc.emu_start(BASE, BASE + 4, count=1)
        print("%-8s OK sp=0x%x" % (name, uc.reg_read(ac.UC_ARM_REG_SP)))
    except unicorn.UcError as e:
        print("%-8s FAIL %s" % (name, e))
