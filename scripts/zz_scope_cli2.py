# -*- coding: utf-8 -*-
"""Vector cli scope add zhitong; restart zhitong; check status"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# list current scope with package ids
print('--- modules (package id) ---')
print(sh('su -c "/data/adb/lspd/cli scope ls"'))
# add zhitong scope to module 146? CLI takes module? try add by pkg
print('--- scope add (try) ---')
print(sh('su -c "/data/adb/lspd/cli modules --help"'))
print('--- cli modules verbose ---')
print(sh('su -c "/data/adb/lspd/cli modules"'))