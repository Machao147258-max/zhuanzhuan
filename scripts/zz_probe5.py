# -*- coding: utf-8 -*-
"""test-1 127.0.0.1:7555: what apps exist now, arch, root, lsp"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:7555'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def run(args, t=120):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== wuba pkgs ===')
log(p('pm list packages | grep -iE "wuba|zhitong|zhuan|58"'))
log('=== all third-party ===')
log(p('pm list packages -3'))
log('=== adb root attempt ===')
r = run([ADB, '-s', D, 'root'], 30); log(r)
time.sleep(3); run([ADB, '-s', D, 'wait-for-device'], 30)
log('id: ' + p('id'))
log('=== lsp files ===')
log(p('ls -la /data/local/tmp/lsp_universal/ 2>/dev/null'))
log('=== ksu ===')
log(p('ls -la /data/adb/ksu/ 2>/dev/null; ls -la /data/adb/ksu/bin/ 2>/dev/null; ls /data/adb/ 2>/dev/null'))
log('=== emulator props ===')
log(p('getprop ro.kernel.qemu; getprop qemu.sf.lcd_density; getprop ro.boot.qemu; getprop ro.secure; getprop ro.debuggable; getprop persist.sys.root_access 2>/dev/null'))

with open(os.path.join(DL, 'probe5_out.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE', len(out), 'sections')