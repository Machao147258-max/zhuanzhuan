# -*- coding: utf-8 -*-
"""Vector cli: modules ls -> scope ls for com.lsp.universal -> scope add zhitong"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- modules ls ---')
print(sh('su -c "/data/adb/lspd/cli modules ls"'))
print('--- scope ls com.lsp.universal ---')
print(sh('su -c "/data/adb/lspd/cli scope ls com.lsp.universal"'))
print('--- scope add ---')
print(sh('su -c "/data/adb/lspd/cli scope add com.lsp.universal net.unitepower.zhitong/0"'))
print('--- scope ls again ---')
print(sh('su -c "/data/adb/lspd/cli scope ls com.lsp.universal"'))