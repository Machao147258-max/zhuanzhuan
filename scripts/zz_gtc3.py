# -*- coding: utf-8 -*-
"""dump lines 3000-3600: ConfigLoader class including getTargetConfig"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
f = os.path.join(WS, 'lsp_classes_dis.txt')
lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()
for j in range(3060, 3400):
    print(j, lines[j][:200])