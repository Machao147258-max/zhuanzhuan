# -*- coding: utf-8 -*-
"""forensics: com.wuba APK abi/libs, emulator native bridge, versions"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('===== abi props =====')
print(p('getprop ro.product.cpu.abi; getprop ro.product.cpu.abilist; getprop ro.dalvik.vm.native.bridge; getprop ro.enable.native.bridge.exec'))
print('===== pm path com.wuba =====')
print(p('pm path com.wuba'))
print('===== native lib dirs (unpacked) =====')
print(p('ls -la /data/app/*/com.wuba*/lib/ 2>/dev/null; echo ---; ls -la /data/app/*/com.wuba*/lib/*/ 2>/dev/null | head -80'))
print('===== version dumpsys =====')
print(p('dumpsys package com.wuba | grep -E "versionName|versionCode|primaryCpuAbi|secondaryCpuAbi"'))
print('===== native bridge files =====')
print(p('ls /system/lib*/libndk_translation.so /system/lib*/libhoudini.so /system/lib*/libdobby.so /system/lib*/libhf*.so 2>/dev/null; getprop ro.dalvik.vm.isa.arm.variant; getprop ro.dalvik.vm.isa.arm64.variant'))