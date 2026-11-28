# -*- coding: utf-8 -*-
"""push + install arm64 zz apk on test-2 (emulator-5556 / 127.0.0.1:16416)"""
import subprocess, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
apk = os.path.join(wd, 'zz_bit64_0.apk')

def run(args, timeout=300):
    p = subprocess.run([ADB] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# list devices
rc, out, err = run(['devices'])
print('devices:\n', out)

# check test-2 state
for serial in ['emulator-5556', '127.0.0.1:16416']:
    rc, out, err = run(['-s', serial, 'get-state'])
    print(serial, 'state:', out.strip(), err.strip())

# install on emulator-5556
serial = 'emulator-5556'
print('pushing', os.path.basename(apk), os.path.getsize(apk))
rc, out, err = run(['-s', serial, 'install', '-r', '-t', apk], timeout=600)
print('install rc', rc)
print('out:', out[-500:])
print('err:', err[-500:])

# verify package
rc, out, err = run(['-s', serial, 'shell', 'pm list packages | grep -i wuba'], timeout=60)
print('packages:', out)