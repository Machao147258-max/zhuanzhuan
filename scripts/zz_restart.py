# -*- coding: utf-8 -*-
"""restart zhitong after CLI scope add; verify hook via status.txt"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def sh(cmd, t=60):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- force-stop ---')
print(sh('am force-stop net.unitepower.zhitong'))
time.sleep(2)
print('--- start ---')
print(sh('monkey -p net.unitepower.zhitong -c android.intent.category.LAUNCHER 1'))
time.sleep(10)
print('--- status tail ---')
print(sh('tail -12 /data/local/tmp/lsp_universal/status.txt'))
print('--- zhitong ps ---')
print(sh('ps -A | grep zhitong'))