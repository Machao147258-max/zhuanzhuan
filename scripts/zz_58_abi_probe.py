# -*- coding: utf-8 -*-
"""test-1: zhuanzhuan ABI (proof of ARM capability), ksu bin/allowlist, binfmt_misc, adb root"""
import subprocess, sys, io, os, zipfile, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def run(args, t=300):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== adb root attempt ===')
r = run([ADB, '-s', D, 'root'], 30)
print(r)
r2 = run([ADB, '-s', D, 'wait-for-device'], 30)
print(r2)
time.sleep = __import__('time').sleep
time.sleep(2)
print('now id:', p('id'))
print('=== ksu bin ===')
print(p('ls -la /data/adb/ksu/bin/ /data/adb/ksu/lib/ 2>/dev/null'))
print('=== allowlist ===')
print(p('cat /data/adb/ksu/.allowlist 2>/dev/null'))
print('=== binfmt_misc ===')
print(p('ls /proc/sys/fs/binfmt_misc/ 2>/dev/null; cat /proc/sys/fs/binfmt_misc/status 2>/dev/null'))
for f in ('qemu-arm', 'qemu-aarch64', 'arm', 'aarch64'):
    out = p('cat /proc/sys/fs/binfmt_misc/%s 2>/dev/null' % f)
    if out.strip():
        print('--%s--\n%s' % (f, out[:400]))
print('=== zhuanzhuan apk abi ===')
path = p('pm path com.wuba.zhuanzhuan').strip()
print(path)
if ':' in path:
    ap = path.splitlines()[0].split(':')[1]
    local = os.path.join(DL, 'zz_abi_probe.apk')
    rr = run([ADB, '-s', D, 'pull', ap, local], 400)
    print(rr[-200:])
    if os.path.exists(local):
        z = zipfile.ZipFile(local)
        abis = set()
        for n in z.namelist():
            if n.startswith('lib/') and n.endswith('.so'):
                parts = n.split('/')
                if len(parts) > 2:
                    abis.add(parts[1])
        print('zhuanzhuan lib ABIs:', sorted(abis))
        os.remove(local)
print('=== zhuanzhuan native process abi ===')
print(p('dumpsys package com.wuba.zhuanzhuan | grep -E "primaryCpuAbi|secondaryCpuAbi"'))