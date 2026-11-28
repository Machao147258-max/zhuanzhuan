# -*- coding: utf-8 -*-
"""read lspd cli + recent lspd logs"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=40):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- cli file ---')
print(sh('su -c "cat /data/adb/lspd/cli"'))
print('--- cli --help (try) ---')
print(sh('su -c "/data/adb/lspd/cli --help"'))
print('--- lspd log listing ---')
print(sh('su -c "ls -lat /data/adb/lspd/log/ | head"'))
print('--- lspd log tail ---')
print(sh('su -c "tail -30 /data/adb/lspd/log/*.log 2>/dev/null | tail -40"'))