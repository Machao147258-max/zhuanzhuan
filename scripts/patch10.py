# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

# 1) fixup 里额外保存绝对指针
old1 = '''            if sval:
                emu.p_sha1 = ptr'''
new1 = '''            if sval:
                emu.p_sha1 = ptr
                emu.app_sign_ptr = ptr'''
assert old1 in s
s = s.replace(old1, new1)

# 2) h_appsign 优先用真实绝对指针
old2 = '''    def h_appsign(self):
        val = self.p_sha1'''
new2 = '''    def h_appsign(self):
        val = getattr(self, "app_sign_ptr", 0) or self.p_sha1'''
assert old2 in s
s = s.replace(old2, new2)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
