# -*- coding: utf-8 -*-
"""search lsp_classes_dis.txt for autoSyncScope / scope write logic"""
import sys, io, re, glob, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
cands = [
    r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lsp_classes_dis.txt',
    r'F:\apk逆向,测试\转转\lsp_classes_dis.txt',
]
f = None
for c in cands:
    if os.path.isfile(c):
        f = c
        break
print('file:', f)
if not f:
    for root in [r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19']:
        for dp, dn, fn in os.walk(root):
            for x in fn:
                if 'lsp' in x.lower() and 'dis' in x.lower():
                    print(' found', os.path.join(dp, x))
    sys.exit(1)
lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()
print('total lines:', len(lines))
pats = ['autoSyncScope', 'modules_config', 'sqlite', 'scope', 'force-stop', 'force_stop', 'content://', 'IPC', 'LSPosed', 'lspd', '|scope', 'addScope', 'removeScope', 'scope_add', 'scope_remove']
for i, ln in enumerate(lines):
    if any(p in ln for p in pats):
        print(i, ln.strip()[:220])