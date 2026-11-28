# -*- coding: utf-8 -*-
"""find GenericHook$1.beforeHookedMethod + mock branch start; show v2 init"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
f = os.path.join(WS, 'lsp_classes_dis.txt')
lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()
# locate beforeHookedMethod method start
for j, ln in enumerate(lines):
    if '.method' in ln and 'beforeHookedMethod' in ln:
        print('BEFORE START at', j, ln)
        for k in range(j, j+200):
            if 'return' in lines[k] and '.end' not in lines[k] and 'goto' not in lines[k]:
                print('  ...showing region till', k)
                break
            print(k, lines[k][:160])
        break