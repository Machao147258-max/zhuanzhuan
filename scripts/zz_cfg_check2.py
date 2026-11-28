# -*- coding: utf-8 -*-
"""verify device config contains onProcess402 and check module logs"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- device config.json (UTF-8) ---')
print(p('cat /data/local/tmp/lsp_universal/config.json'))
print()
print('--- onProcess402 in config? ---')
print(p('grep -c "onProcess402" /data/local/tmp/lsp_universal/config.json'))