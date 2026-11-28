# -*- coding: utf-8 -*-
"""identify which device is 测试-1: dump per-device identity + com.wuba install"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
DEVS = ['127.0.0.1:16416', '127.0.0.1:7555', 'emulator-5556', 'emulator-5560']

def p(d, cmd, t=60):
    r = subprocess.run([ADB, '-s', d, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

for d in DEVS:
    print('='*10, d, '='*10)
    print('model:', p(d, 'getprop ro.product.model').strip())
    print('name/device:', p(d, 'getprop ro.product.name; getprop ro.product.device').replace('\n',' / ').strip())
    print('sdk:', p(d, 'getprop ro.build.version.sdk').strip(), 'abi:', p(d, 'getprop ro.product.cpu.abilist').strip())
    print('serial:', p(d, 'getprop ro.serialno; getprop ro.boot.serialno').replace('\n',' / ').strip())
    print('wuba pkg:', p(d, 'pm list packages | grep -i wuba').replace('\n',' ').strip() or '(none)')
    # hostname/alias hints
    print('device name hint:', p(d, 'settings get global device_name 2>/dev/null').strip())
    print()