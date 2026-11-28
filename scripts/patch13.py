# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()
old = '''        print("    sign:", got, "want:", want, "MATCH" if got == want else "MISMATCH")
        if got == want:
            ok += 1'''
new = '''        gs = got.decode("utf-8", "ignore") if isinstance(got, (bytes, bytearray)) else (got or "")
        match = gs.strip().lower() == str(want).strip().lower()
        print("    sign:", gs, "want:", want, "MATCH" if match else "MISMATCH")
        if match:
            ok += 1'''
assert old in s
io.open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
print("ok")
