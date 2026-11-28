# -*- coding: utf-8 -*-
"""inspect lsp logs dir + find skip logic in disassembly"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- logs dir ---')
print(p('ls -la /data/local/tmp/lsp_universal/logs 2>&1 | head -30'))
print('--- logs tail ---')
print(p('for f in /data/local/tmp/lsp_universal/logs/*; do echo "== $f"; tail -5 "$f"; done 2>&1 | tail -60'))

# ---- find skip logic locally ----
f = os.path.join(WS, 'lsp_classes_dis.txt')
print('dis file exists:', os.path.isfile(f))
if os.path.isfile(f):
    lines = open(f, encoding='utf-8', errors='ignore').read().splitlines()
    print('lines:', len(lines))
    # find 'skip' string usage context
    for i, ln in enumerate(lines):
        if '"skip"' in ln or "'skip'" in ln or 'skip]' in ln or 'skip)' in ln and 'const/4' in ln:
            lo = max(0, i-6); hi = min(len(lines), i+4)
            print('--- around', i, '---')
            for j in range(lo, hi):
                print(j, lines[j][:200])
            print()