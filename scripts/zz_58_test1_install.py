# -*- coding: utf-8 -*-
"""test-1 deep env: arch, native bridge, translation libs; install 58 apk; reproduce crash"""
import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'
APK = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\wuba58_0.apk'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def run(args, t=300):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== arch ===')
print(p('uname -m; getprop ro.product.cpu.abi; getprop ro.product.cpu.abilist; getprop ro.board.platform'))
print('=== native bridge ===')
print(p('getprop ro.dalvik.vm.native.bridge; getprop ro.enable.native.bridge.exec; getprop ro.dalvik.vm.isa.arm.variant; getprop ro.dalvik.vm.isa.arm64.variant'))
print('=== translation libs ===')
print(p('ls -la /system/lib*/libndk_translation.so /system/lib*/libhoudini.so /system/lib*/libdobby.so /system/lib*/libhf*.so /apex/com.android.art/lib*/libndk_translation.so 2>/dev/null'))
print('=== zygote arm64 support ===')
print(p('ls /system/bin/*zygote*; cat /system/bin/app_process* 2>/dev/null | head -5; getprop ro.zygote'))
print('=== install 58 ===')
r = run([ADB, '-s', D, 'install', '-r', '-d', APK], 600)
print(r[-2000:])
print('=== pm path after install ===')
print(p('pm path com.wuba'))
print('=== launch and capture crash ===')
p('logcat -c')
r = run([ADB, '-s', D, 'shell', 'monkey -p com.wuba -c android.intent.category.LAUNCHER 1'], 60)
print(r[-500:])
time.sleep(12)
print('=== focus ===')
print(p('dumpsys window | grep mCurrentFocus'))
print('=== crash log ===')
out = p('logcat -d -s AndroidRuntime:E 2>/dev/null | tail -60')
print(out if out.strip() else '(no crash)')