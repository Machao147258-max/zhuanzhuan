# -*- coding: utf-8 -*-
"""locate smali classes referencing risk strings (compat/emulator detection)"""
import os, sys, io, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

# find smali roots
roots = [d for d in glob.glob(wd + r'\zz_smali*') if os.path.isdir(d)]
print('smali roots:', roots)

kws = ['兼容性风险', '安全风险', '模拟器', '兼容性', '安全检测']
# unicode-escaped smali const-string forms
def esc(s):
    return ''.join('\\u%04x' % ord(c) for c in s)

hits = {}
for root in roots:
    base = os.path.basename(root)
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if not f.endswith('.smali'):
                continue
            p = os.path.join(dp, f)
            try:
                txt = open(p, 'r', encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            for kw in kws:
                if kw in txt or esc(kw) in txt:
                    hits.setdefault(kw, []).append((base, p))
                    break
for kw, paths in hits.items():
    print()
    print('###', kw, '->', len(paths))
    seen = set()
    for base, p in paths[:15]:
        rel = os.path.relpath(p, wd)
        if rel in seen: continue
        seen.add(rel)
        print('  ', rel)