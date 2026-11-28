# -*- coding: utf-8 -*-
"""search beforeHookedMethod / XC_MethodHook in all lsp dis files"""
import sys, io, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
for pat in ['lsp_classes_dis.txt', 'lsp_classes*.txt', '*dis*.txt']:
    for f in glob.glob(os.path.join(WS, pat)):
        try:
            lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()
            hits = [j for j, ln in enumerate(lines) if ('beforeHookedMethod' in ln or 'XC_MethodHook' in ln) and '.method' in ln]
            if hits:
                print('FILE', f, 'lines:', len(lines), 'hits:', hits[:10])
        except Exception as e:
            print('err', f, e)