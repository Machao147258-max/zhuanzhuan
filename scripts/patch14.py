# -*- coding: utf-8 -*-
import io, os
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()
old = '''    ok = 0
    for payload, dev, want in cases:'''
new = '''    import os as _os
    if _os.environ.get("ZZ_INPUT"):
        cases.append((_os.environ["ZZ_INPUT"].encode(), _os.environ.get("ZZ_DEV", "testdeviceid0123456789").encode(), ""))
    ok = 0
    for payload, dev, want in cases:'''
assert old in s
io.open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
print("ok")
