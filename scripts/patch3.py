# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

old = '''    def _ret(self, val=0, extra=None):
        lr = self.reg_read("lr")
        self.reg_write("r0", val)
        if extra:
            for r, v in extra.items():
                self.reg_write(r, v)
        self.reg_write("pc", (lr | 1) & ~1)'''
new = '''    def _ret(self, val=0, extra=None):
        lr = self.reg_read("lr")
        self.reg_write("r0", val)
        if extra:
            for r, v in extra.items():
                self.reg_write(r, v)
        self.reg_write("pc", lr & ~1)
        # 写 pc 可能清掉 T 位 -> 每次返回都强制 Thumb 态
        self._force_thumb()

    def _force_thumb(self):
        import unicorn.arm_const as ac
        c = self.ql.uc.reg_read(ac.UC_ARM_REG_CPSR)
        self.ql.uc.reg_write(ac.UC_ARM_REG_CPSR, (c | 0x20) & 0xFFFFFFFF)'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
