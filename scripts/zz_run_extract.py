# -*- coding: utf-8 -*-
"""re-extract with python capture to utf-8 file"""
import sys, io, re, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
script = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_lsp_extract.py'
out = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lsp_extract.txt'
r = subprocess.run(['python', script], capture_output=True, timeout=120)
data = (r.stdout + r.stderr).decode('utf-8', errors='replace')
with open(out, 'w', encoding='utf-8') as f:
    f.write(data)
print('rc', r.returncode, 'bytes', len(data))
print(data[:1500])