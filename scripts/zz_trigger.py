# -*- coding: utf-8 -*-
"""trigger autoSyncScope via touch config.json; watch status.txt & lspd logs"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=40):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# 1. touch config.json to trigger FileObserver reload -> autoSyncScope
print('--- touch config.json ---')
print(sh('touch /data/local/tmp/lsp_universal/config.json'))
time.sleep(8)
# 2. check status tail
print('--- status tail ---')
print(sh('tail -20 /data/local/tmp/lsp_universal/status.txt'))
# 3. check lspd runs / logs
print('--- lspd procs ---')
print(sh('ps -A | grep -iE "lspd|daemon|zygote" | head -20'))
print('--- lspd log dirs ---')
print(sh('ls -la /data/adb/lspd/ 2>&1; ls -la /data/adb/lspd/logs 2>&1 | head'))
# 4. zhitong alive?
print('--- zhitong alive ---')
print(sh('ps -A | grep zhitong'))