# -*- coding: utf-8 -*-
"""scan all smali volumes for compat-risk strings (chinese + unicode escape)"""
import os, sys, io, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def esc(s):
    return ''.join('\\u%04x' % ord(c) for c in s)

kws = ['兼容性风险', '安全风险', '存在兼容', '兼容性', '存在风险', '风险提示', '检测到风险', '模拟器检测', '安全检测']
roots = [wd + r'\zz_smali2', wd + r'\zz_smali7', wd + r'\zz_smali7b']
hits = {}
total = 0
for root in roots:
    if not os.path.isdir(root):
        continue
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'):
                continue
            total += 1
            p = os.path.join(dp, f)
            try:
                txt = open(p, 'r', encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            for kw in kws:
                if kw in txt or esc(kw) in txt:
                    hits.setdefault(kw, []).append(os.path.relpath(p, wd))
                    break
print('total smali:', total)
for kw, paths in hits.items():
    print()
    print('### %s -> %d' % (kw, len(paths)))
    for p in paths[:25]:
        print('  ', p)