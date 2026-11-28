# -*- coding: utf-8 -*-
"""pull LSP-U / GenericHook registration errors + hook status detail"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- full status zhitong block ---')
out = p('grep -n -A6 "zhitong" /data/local/tmp/lsp_universal/status.txt | tail -40')
print(out)
print('--- logcat LSP-U/GenericHook errors ---')
out2 = p('logcat -d -s LSP-U:* LSPosed:* GenericHook:* 2>/dev/null')
for ln in out2.splitlines():
    low = ln.lower()
    if any(k in low for k in ['error', 'exception', 'not found', 'fail', 'skip', 'register', 'onprocess402', 'registerlogin', 'zhitong', 'mock']):
        print(ln[:400])