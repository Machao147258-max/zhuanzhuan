# -*- coding: utf-8 -*-
"""check lsp_universal logs for net_capture payloads"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- logs dir listing ---')
print(p('ls -laR /data/local/tmp/lsp_universal/ 2>&1 | head -60'))
print('--- grep job5156/login in logs ---')
print(p('grep -rl "job5156\\|dynamic/login" /data/local/tmp/lsp_universal/ 2>/dev/null'))
print('--- any files with 402 ---')
print(p('grep -rl "402" /data/local/tmp/lsp_universal/ 2>/dev/null | head'))