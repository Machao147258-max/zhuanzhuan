# -*- coding: utf-8 -*-
"""run dexdump via subprocess, fix encoding"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
dex = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lsp_classes.dex'
out = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\lsp_classes_dis.txt'
r = subprocess.run([r'D:\androidsdk\Sdk\build-tools\36.0.0\dexdump.exe', '-d', dex],
                   capture_output=True, timeout=300)
data = r.stdout.decode('utf-8', errors='replace')
print('rc:', r.returncode, 'bytes:', len(r.stdout), 'lines:', data.count('\n'))
with open(out, 'w', encoding='utf-8') as f:
    f.write(data)
# summary: class descriptors
import re
classes = re.findall(r"Class descriptor\s*:\s*'([^']*)'", data)
print('classes:', len(classes))
for c in classes:
    print(' ', c)