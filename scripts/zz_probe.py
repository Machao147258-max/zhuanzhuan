# -*- coding: utf-8 -*-
"""probe device: su, sqlite3, lspd dir, remount capability"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=30):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

for cmd in [
    'which sqlite3; sqlite3 --version 2>&1 | head -1',
    'which su; su -c id 2>&1',
    'ls -la /data/adb/lspd/ 2>&1',
    'ls -la /data/adb/lspd/bin 2>&1',
    'ls /data/adb/lspd/config 2>&1',
    'ls -la /data/local/tmp/lsp_universal/ 2>&1',
    'getprop ro.kernel.qemu',
]:
    print('$', cmd)
    print(sh(cmd).strip()[:600])
    print()