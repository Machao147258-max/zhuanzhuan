# -*- coding: utf-8 -*-
"""test-1 new serial 127.0.0.1:7555 - re-probe arch + lsp + 58 status (post-reboot)"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:7555'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out_lines = []
def log(s): out_lines.append(s)

log('=== id ===\n' + p('id'))
log('=== arch ===\n' + p('uname -m; getprop ro.product.cpu.abilist; getprop ro.product.cpu.abi; getprop ro.hardware; getprop ro.product.model'))
log('=== native bridge ===\n' + p('getprop ro.dalvik.vm.native.bridge; getprop ro.dalvik.vm.isa.arm.variant; getprop ro.dalvik.vm.isa.arm64.variant'))
log('=== binfmt ===\n' + p('ls /proc/sys/fs/binfmt_misc/'))
log('=== linker ===\n' + p('ls -la /system/bin/linker* 2>/dev/null; ls -la /system/lib/libc.so /system/lib64/libc.so 2>/dev/null'))
log('=== zygote ===\n' + p('getprop ro.zygote; ls /system/bin/app_process* 2>/dev/null'))
log('=== lsp status ===\n' + p('tail -20 /data/local/tmp/lsp_universal/status.txt 2>/dev/null'))
log('=== 58 installed? ===\n' + p('pm path com.wuba'))
log('=== zhuanzhuan abi ===\n' + p('dumpsys package com.wuba.zhuanzhuan | grep -E "primaryCpuAbi|secondaryCpuAbi"'))
log('=== ksu bin ===\n' + p('ls /data/adb/ksu/bin/ 2>/dev/null'))

with open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\probe3_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines))
print('WROTE probe3_out.txt', len(out_lines), 'sections')