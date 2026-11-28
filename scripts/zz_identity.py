# -*- coding: utf-8 -*-
"""identity check per 识别日志 v6: tag file + modules + ksu context + model, for all candidate ports"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'

def sh(cmd, t=30):
    r = subprocess.run(cmd, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

ports = ['16416', '16384', '16448', '16480']
r = subprocess.run([ADB, 'devices'], capture_output=True, timeout=30)
log('adb devices:\n' + r.stdout.decode('utf-8', errors='replace').strip())

for port in ports:
    subprocess.run([ADB, 'connect', '127.0.0.1:' + port], capture_output=True, timeout=30)
    ser = '127.0.0.1:' + port
    log('===== %s =====' % ser)
    tag = sh([ADB, '-s', ser, 'shell', 'cat /sdcard/emulator_tag.txt 2>/dev/null']).strip()
    log('tag: ' + (tag or '(none)'))
    model = sh([ADB, '-s', ser, 'shell', 'getprop ro.product.model']).strip()
    log('model: ' + model)
    su = sh([ADB, '-s', ser, 'shell', "su -c id 2>/dev/null"]).strip()
    log('su id: ' + (su or '(none)'))
    mods = sh([ADB, '-s', ser, 'shell', 'ls /data/adb/modules/ 2>/dev/null | head -8']).strip()
    log('modules: ' + (mods.replace('\n', ', ') or '(none)'))
    zz = sh([ADB, '-s', ser, 'shell', 'pm list packages | grep -i wuba.zhuanzhuan']).strip()
    log('zhuanzhuan pkg: ' + (zz or '(none)'))
    log('')

open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\test2_identity.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))