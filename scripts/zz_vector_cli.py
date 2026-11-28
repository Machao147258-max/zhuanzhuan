# -*- coding: utf-8 -*-
"""use Vector CLI: scope/modules/status; grep verbose log for zhitong uid 10055"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- cli status ---')
print(sh('su -c "/data/adb/lspd/cli status"'))
print('--- cli modules list ---')
print(sh('su -c "/data/adb/lspd/cli modules list"'))
print('--- cli scope --help ---')
print(sh('su -c "/data/adb/lspd/cli scope --help"'))
print('--- cli scope list ---')
print(sh('su -c "/data/adb/lspd/cli scope list"'))
print('--- verbose log: zhitong/10055 mentions ---')
print(sh('su -c "grep -aE \\"10055|zhitong|unitepower\\" /data/adb/lspd/log/verbose_*.log | tail -40"'))