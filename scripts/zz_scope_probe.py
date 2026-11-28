# -*- coding: utf-8 -*-
"""on-device sqlite3: inspect scope, insert zhitong if missing"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=30):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

DB = '/data/adb/lspd/config/modules_config.db'
print(sh('su -c "sqlite3 %s \\".tables\\""' % DB))
print('--- scope (module 146) ---')
print(sh('su -c "sqlite3 %s \\"SELECT * FROM scope WHERE mid=146;\\""' % DB))
print('--- modules ---')
print(sh('su -c "sqlite3 %s \\"SELECT * FROM modules WHERE mid=146;\\""' % DB))
# inspect schema of scope
print('--- schema ---')
print(sh('su -c "sqlite3 %s \\".schema scope\\""' % DB))