# -*- coding: utf-8 -*-
"""test-1 root capability + translation layer ISA support"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def ps(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', 'su -c "%s"' % cmd.replace('"','\\"')], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== su/root ===')
print('su -c id:', ps('id'))
print('which su:', p('which su; ls -la /system/bin/su /system/xbin/su /data/adb/magisk 2>/dev/null'))
print('kernelSU?:', p('ls -la /data/adb/ksu 2>/dev/null; getprop init.svc.ksud 2>/dev/null'))
print('resetprop?:', p('ls -la /data/adb/magisk/resetprop /system/bin/resetprop 2>/dev/null'))
print('=== translation layer ===')
print('libnb:', p('ls -la /system/lib/libnb.so /system/lib64/libnb.so 2>/dev/null'))
print('nb props:', p('getprop ro.dalvik.vm.native.bridge; getprop ro.dalvik.vm.isa.arm.variant; getprop ro.dalvik.vm.isa.arm64.variant; getprop ro.enable.native.bridge.exec'))
print('translation config:', p('ls /system/etc/*nb* /system/etc/*trans* /system/etc/*houdini* 2>/dev/null; cat /system/etc/libnb.config 2>/dev/null | head -5'))
print('=== current abilist props (writable?) ===')
print(ps('getprop ro.product.cpu.abilist; getprop ro.product.cpu.abi; getprop ro.dalvik.vm.isa.arm.variant'))
print('=== mounts ===')
print(p('mount | grep -E " /system | /system_root | / " | head'))