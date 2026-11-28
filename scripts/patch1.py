# -*- coding: utf-8 -*-
import io

p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
lines = io.open(p, encoding='utf-8').read().split('\n')
assert lines[298].strip().startswith('# Thumb'), repr(lines[298])
new = [
    '        # Thumb mode: write unicorn CPSR.T',
    '        import unicorn.arm_const as ac',
    '        cpsr0 = self.ql.uc.reg_read(ac.UC_ARM_REG_CPSR)',
    '        newc = (cpsr0 | 0x20) & 0xFFFFFFFF',
    '        self.ql.uc.reg_write(ac.UC_ARM_REG_CPSR, newc)',
    '        print("[*] cpsr 0x%08x -> 0x%08x T=%d" % (cpsr0, newc, (newc >> 5) & 1))',
]
lines[298:303] = new
io.open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('patched ok')
