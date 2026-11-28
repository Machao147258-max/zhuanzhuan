# -*- coding: utf-8 -*-
"""find GenericHook class region + mock handling in disassembly"""
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
f = os.path.join(WS, 'lsp_classes_dis.txt')
lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()
print('lines:', len(lines))
# locate GenericHook class
g = [i for i, ln in enumerate(lines) if 'GenericHook' in ln and 'class ' in ln]
print('class hits:', g[:10])
# find methods with 'mock' in name
m = [i for i, ln in enumerate(lines) if '.method' in ln and ('mock' in ln.lower())]
print('mock method hits:', len(m))
for i in m[:30]:
    print(i, lines[i][:160])
# find HookInfo parsing (mockReturnType) 
mm = [i for i, ln in enumerate(lines) if 'mockReturnType' in ln]
print('mockReturnType hits:', len(mm))
for i in mm[:10]:
    print(i, lines[i][:180])