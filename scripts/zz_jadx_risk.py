# -*- coding: utf-8 -*-
"""search jadx java sources for compat-risk strings"""
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
root = r'F:\apk逆向,测试\转转\jadx_out'
kws = ['兼容性风险', '兼容风险', '存在兼容', '安全检测-模拟器', '您的手机存在安全风险', '模拟器检测', '检测到模拟器']
hits = {}
for dp, dn, fn in os.walk(root):
    for f in fn:
        if not f.endswith('.java'):
            continue
        p = os.path.join(dp, f)
        try:
            txt = open(p, 'r', encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        for kw in kws:
            if kw in txt:
                hits.setdefault(kw, []).append(p)
print('=== jadx hits ===')
for kw, ps in hits.items():
    print()
    print('###', kw, '->', len(ps))
    for p in ps[:10]:
        print('  ', os.path.relpath(p, root))