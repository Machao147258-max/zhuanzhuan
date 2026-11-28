# -*- coding: utf-8 -*-
"""test-1 arch deep-dive + install 58 + launch reproduce"""
import subprocess, sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'
APK = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\wuba58_0.apk'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def run(args, t=600):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== arch ===')
print(p('uname -m; getprop ro.product.cpu.abi; getprop ro.product.cpu.abilist; getprop ro.hardware; getprop ro.kernel.qemu; getprop qemu.hw.mainkeys 2>/dev/null'))
print('=== cpuinfo ===')
print(p('grep -m4 -E "model name|Features|Hardware|Processor" /proc/cpuinfo'))
print('=== native bridge ===')
print(p('getprop ro.dalvik.vm.native.bridge; getprop ro.enable.native.bridge.exec'))
print('=== install 58 ==')
r = run([ADB, '-s', D, 'install', '-r', '-d', APK], 600)
print(r[-1500:])