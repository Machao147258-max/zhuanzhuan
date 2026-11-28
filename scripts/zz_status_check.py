# -*- coding: utf-8 -*-
"""check status + generichook registration logs"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- status ---')
print(p('cat /data/local/tmp/lsp_universal/status.txt'))
print('--- logs dir ---')
print(p('ls -la /data/local/tmp/lsp_universal/logs/'))
print('--- grep onProcess402 in logs ---')
print(p('grep -r "onProcess402\\|RegisterLoginPresenter" /data/local/tmp/lsp_universal/logs/ 2>/dev/null | head -20'))