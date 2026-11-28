# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()
old = '    def _ret(self, val=0, extra=None):\n        lr = self.reg_read("lr")'
new = ('    def _ret(self, val=0, extra=None):\n'
       '        import os as _os\n'
       '        if _os.environ.get("QDBG"):\n'
       '            print("RET val=0x%x lr=0x%x" % (val, self.reg_read("lr")))\n'
       '        lr = self.reg_read("lr")')
assert old in s
io.open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
print("ok")
