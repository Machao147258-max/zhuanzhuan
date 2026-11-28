# -*- coding: utf-8 -*-
"""test-1 (emulator-5560) environment: lsp module files, config, 58 apk presence, storage"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = 'emulator-5560'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('===== lsp dir =====')
print(p('ls -la /data/local/tmp/lsp_universal/ 2>/dev/null; echo ---; ls -la /data/adb/lspd/ 2>/dev/null'))
print('===== lsp cli status =====')
print(p('su -c "/data/adb/lspd/cli status" 2>/dev/null; su -c "/data/adb/lspd/cli modules ls" 2>/dev/null; su -c "/data/adb/lspd/cli scope ls com.lsp.universal" 2>/dev/null'))
print('===== config.json on test-1 =====')
print(p('cat /data/local/tmp/lsp_universal/config.json 2>/dev/null | head -c 3000'))
print('===== 58 apk candidates =====')
print(p('ls -la /data/local/tmp/*.apk /sdcard/Download/*.apk /sdcard/*.apk 2>/dev/null'))
print('===== installed wuba pkgs =====')
print(p('pm list packages | grep -i wuba'))
print('===== root check =====')
print(p('su -c id 2>/dev/null; ls /system/bin/su 2>/dev/null'))