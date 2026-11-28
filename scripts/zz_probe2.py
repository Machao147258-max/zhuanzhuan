# -*- coding: utf-8 -*-
"""test-1 full env probe v2 - direct stdout, no persisted wrapper"""
import subprocess, sys, io, os, zipfile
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

print('########## ARCH ##########')
print('uname:', p('uname -m; uname -a | head -1'))
print('abilist:', p('getprop ro.product.cpu.abilist; echo; getprop ro.product.cpu.abilist32; echo; getprop ro.product.cpu.abilist64'))
print('abi:', p('getprop ro.product.cpu.abi; getprop ro.product.cpu.abi2'))
print('nb:', p('getprop ro.dalvik.vm.native.bridge; getprop ro.enable.native.bridge.exec; getprop ro.dalvik.vm.isa.arm.variant; getprop ro.dalvik.vm.isa.arm64.variant'))
print('hw:', p('getprop ro.hardware; getprop ro.board.platform; getprop ro.product.model'))

print('########## BINFMT ##########')
for f in ('qemu-arm', 'qemu-aarch64', 'arm', 'aarch64', 'arm64_dyn', 'arm64_exe', 'arm_dyn', 'arm_exe'):
    out = p('cat /proc/sys/fs/binfmt_misc/%s 2>/dev/null' % f)
    if out.strip() and 'No such' not in out:
        print('-- %s --\n%s' % (f, out[:300]))

print('########## ZHuanZhuan splits & native ##########')
paths = p('pm path com.wuba.zhuanzhuan').strip()
print('pm path lines:')
print(paths)
for line in paths.splitlines():
    if ':' in line:
        ap = line.split(':',1)[1]
        print('---', os.path.basename(ap), '---')
        print(p('ls -la %s; readelf -h %s 2>/dev/null | grep -E "Class|Machine" ' % (ap, ap)) if p('ls %s' % ap).strip() else '(missing)')
print('primaryCpuAbi:', p('dumpsys package com.wuba.zhuanzhuan | grep -E "primaryCpuAbi|secondaryCpuAbi|legacyNativeLibraryDir"'))
print('running?', p('pidof com.wuba.zhuanzhuan'))

print('########## 58 (com.wuba) ##########')
paths = p('pm path com.wuba').strip()
print('pm path lines:', paths)

print('########## KSU ##########')
print(p('ls -la /data/adb/ksu/bin/ 2>/dev/null'))
print(p('cat /data/adb/ksu/.allowlist 2>/dev/null'))

print('########## 58 apk full lib listing ##########')
apk58 = os.path.join(DL, 'wuba58_0.apk')
if os.path.exists(apk58):
    z = zipfile.ZipFile(apk58)
    libs = {}
    total_so = 0
    for n in z.namelist():
        if n.startswith('lib/') and n.endswith('.so'):
            total_so += 1
            parts = n.split('/')
            libs.setdefault(parts[1], []).append('/'.join(parts[2:]))
    print('total .so entries:', total_so)
    for abi, files in libs.items():
        print('ABI %s: %d -> %s' % (abi, len(files), ', '.join(sorted(files)[:6])))
else:
    print('wuba58_0.apk missing at', apk58)