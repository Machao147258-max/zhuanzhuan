# -*- coding: utf-8 -*-
"""extract MainHook + ConfigLoader + GenericHook from lsp disasm"""
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
data = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lsp_classes_dis.txt', encoding='utf-8').read()

def extract_class(name):
    m = re.search(r"Class descriptor\s*:\s*'" + re.escape(name) + r"';.*?(?=\nClass descriptor|$)", data, re.S)
    return m.group(0) if m else None

for cls in ['Lcom/lsp/universal/MainHook;',
            'Lcom/lsp/universal/ConfigLoader;',
            'Lcom/lsp/universal/hooks/GenericHook;']:
    out = extract_class(cls)
    print('================', cls, 'len', len(out) if out else 0)
    if out:
        print(out[:7000])
        print('...[truncated]...' if len(out) > 7000 else '')