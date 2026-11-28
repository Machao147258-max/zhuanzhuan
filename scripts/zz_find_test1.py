# -*- coding: utf-8 -*-
"""enumerate adb devices to find 测试-1"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'

def run(args, t=30):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('--- devices -l ---')
print(run([ADB, 'devices', '-l']))
print('--- try common MuMu / emulator ports ---')
for port in ('16384', '16416', '7555', '5555', '62001', '21503', '5554', '5556'):
    out = run([ADB, 'connect', '127.0.0.1:%s' % port])
    if 'connected' in out:
        print('connect %s -> %s' % (port, out.strip()))
print('--- devices after connects ---')
print(run([ADB, 'devices', '-l']))