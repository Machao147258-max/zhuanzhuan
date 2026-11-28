# -*- coding: utf-8 -*-
"""test-1: verify 32-bit arm runtime + resetprop abilist + restart framework + install 58"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'   # test-1 canonical serial (same as 7555/5561/16480)
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
APK = os.path.join(DL, 'wuba58_0.apk')

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def run(args, t=300):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== id ===')
log(p('id'))
log('=== abilist before ===')
log(p('getprop ro.product.cpu.abilist; getprop ro.product.cpu.abilist32; getprop ro.product.cpu.abi; getprop ro.zygote'))
log('=== 32-bit runtime ===')
log(p('ls -la /system/bin/app_process32 /system/bin/linker /system/lib/libc.so /system/lib64/libc.so 2>/dev/null'))
log('=== ksu resetprop available ===')
log(p('ls -la /data/adb/ksu/bin/resetprop 2>/dev/null'))
log('=== resetprop add armeabi-v7a ===')
log(p('resetprop ro.product.cpu.abilist "x86_64,armeabi-v7a,x86,arm64-v8a"; resetprop ro.product.cpu.abilist32 "armeabi-v7a,x86"; resetprop ro.product.cpu.abi "x86_64"'))
log('=== verify ===')
log(p('getprop ro.product.cpu.abilist; getprop ro.product.cpu.abilist32'))
log('=== stop/start framework ===')
log(p('setprop ctl.restart zygote 2>&1') if False else '')
# restart system via adb reboot is heavy; try restart zygote via stop;start
log(p('stop; sleep 2; start; echo restarted'))
time.sleep(20)
log(p('getprop sys.boot_completed'))
log('=== abilist after restart ===')
log(p('getprop ro.product.cpu.abilist; getprop ro.product.cpu.abilist32'))

with open(os.path.join(DL, 'reset_out.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')