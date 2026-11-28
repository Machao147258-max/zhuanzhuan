# -*- coding: utf-8 -*-
"""deep scan smali7b for all risk-related xrefs; dump a.smali context"""
import os, sys, io, re, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
root = wd + r'\zz_smali7b'

def esc(s):
    return ''.join('\\u%04x' % ord(c) for c in s)

# pattern list covering chinese + escaped + english
pats = {
    'compat_ch': re.compile(r'兼容性?风险|存在兼容|兼容性检测'),
    'risk_ch': re.compile(r'安全风险|有风险|风险提示|危险环境|检测到风险'),
    'emulator': re.compile(r'模拟器|emulator|Emulator|EMULATOR'),
    'root': re.compile(r'isRooted|is_root|isRoot|RootCheck|rootCheck|checkRoot|SU检测|检测root|su\.binary|which.+"su"'),
    'hook_detect': re.compile(r'Frida|frida|Xposed|xposed|LSPosed|Substrate|hook检测|检测Hook'),
}

hits = {}
total = 0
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
        for name, pat in pats.items():
            if pat.search(txt):
                # collect matched line number info
                hits.setdefault(name, []).append((os.path.relpath(p, wd), txt))
                break
print('smali files total:', total)
for name, lst in hits.items():
    print()
    print('###', name, '->', len(lst), 'files')
    for rel, txt in lst[:20]:
        print('  ', rel)

# dump the known hit a.smali for emulator
p = root + r'\i\r0\q\h\a.smali'
if os.path.exists(p):
    print()
    print('===== i/r0/q/h/a.smali (first 120 lines) =====')
    lines = open(p, 'r', encoding='utf-8', errors='ignore').read().splitlines()
    for i, l in enumerate(lines[:120]):
        print('%4d %s' % (i+1, l))