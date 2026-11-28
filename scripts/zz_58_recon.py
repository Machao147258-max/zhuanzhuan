# -*- coding: utf-8 -*-
"""locate 58 app (com.wuba.*), grab crash logs, check lsp scope status"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('===== wuba packages =====')
print(p('pm list packages | grep -i wuba'))
print('===== recent crash logs (AndroidRuntime) =====')
out = p('logcat -d -s AndroidRuntime:E 2>/dev/null | tail -120')
print(out if out.strip() else '(no AndroidRuntime entries)')
print('===== lsp scope for universal module =====')
print(p('su -c "/data/adb/lspd/cli scope ls com.lsp.universal" 2>/dev/null'))
print('===== lsp modules =====')
print(p('su -c "/data/adb/lspd/cli modules ls" 2>/dev/null'))