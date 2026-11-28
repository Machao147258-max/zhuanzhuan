# -*- coding: utf-8 -*-
"""test-1: true arch confirmation - kernel, cpuinfo, linkers, bionic 32-bit libs, zygote"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('### /proc/cpuinfo (head) ###')
print(p('head -20 /proc/cpuinfo'))
print('### kernel cmdline ###')
print(p('cat /proc/cmdline'))
print('### linker binaries ELF ###')
print(p('ls -la /system/bin/linker* /apex/com.android.runtime/bin/linker* 2>/dev/null'))
print(p('od -A x -t x1z -N16 /system/bin/linker64 2>/dev/null | head -2'))
print(p('od -A x -t x1z -N16 /system/bin/linker 2>/dev/null | head -2'))
print('### 32-bit bionic libs present? ###')
print(p('ls -la /system/lib/libc.so /system/lib64/libc.so /apex/com.android.runtime/lib/bionic/libc.so /apex/com.android.runtime/lib64/bionic/libc.so 2>/dev/null'))
print('### zygote image ###')
print(p('getprop ro.zygote; ls -la /system/bin/app_process*; od -A x -t x1z -N16 /system/bin/app_process64 2>/dev/null | head -1'))
print('### binfmt full list ###')
print(p('ls /proc/sys/fs/binfmt_misc/'))
print('### app ops: check app_process64 machine via ps ###')
print(p('ps -A | grep -E "zygote|system_server" | head -5'))
print(p('cat /proc/$(pgrep -f zygote64 | head -1)/comm 2>/dev/null; echo; ls -la /proc/$(pgrep -f zygote64 | head -1)/exe 2>/dev/null'))
print('### houdini present? ###')
print(p('ls -la /system/bin/houdini* /system/lib*/libhoudini* /system/lib*/arm64/* 2>/dev/null | head -20'))