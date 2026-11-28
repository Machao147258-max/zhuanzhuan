# -*- coding: utf-8 -*-
"""Sandy(5557) 58 status + houdini arm32 presence + 58 apk variants"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(d, cmd, t=60):
    r = subprocess.run([ADB, '-s', d, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

for dev, name in [('127.0.0.1:5557', 'SANDY'), ('127.0.0.1:16416', '16416')]:
    log('########## %s (%s) ##########' % (name, dev))
    log('arch: ' + p(dev, 'uname -m; getprop ro.product.cpu.abilist; getprop ro.hardware; getprop ro.product.model'))
    log('58: ' + p(dev, 'pm path com.wuba'))
    log('58 abi: ' + p(dev, 'dumpsys package com.wuba | grep -E "primaryCpuAbi|secondaryCpuAbi"'))
    log('translate libs: ' + p(dev, 'ls /system/lib*/libndk_translation.so /system/lib*/libhoudini.so /system/bin/houdini* /apex/com.android.art/lib*/libndk* 2>/dev/null | head'))
    log('binfmt: ' + p(dev, 'ls /proc/sys/fs/binfmt_misc/ 2>/dev/null'))

# 58 apk in DL - check if multiple variants
log('########## local 58 apks ##########')
for f in os.listdir(DL):
    if 'wuba58' in f or '58' in f:
        log(f + ' ' + str(os.path.getsize(os.path.join(DL, f))))

# sandy 58 apk pull & ABI check
log('########## sandy 58 apk abi ##########')
path = p('127.0.0.1:5557', 'pm path com.wuba').strip()
if ':' in path:
    ap = path.splitlines()[0].split(':',1)[1]
    local = os.path.join(DL, 'wuba58_sandy.apk')
    r = subprocess.run([ADB, '-s', '127.0.0.1:5557', 'pull', ap, local], capture_output=True, timeout=400)
    log(r.stdout.decode('utf-8','replace')[-200:] + r.stderr.decode('utf-8','replace')[-200:])
    if os.path.exists(local):
        import zipfile
        z = zipfile.ZipFile(local)
        abis = {}
        for n in z.namelist():
            if n.startswith('lib/') and n.endswith('.so'):
                parts = n.split('/')
                if len(parts) > 2:
                    abis.setdefault(parts[1], 0)
                    abis[parts[1]] += 1
        log('sandy 58 lib ABIs: %s' % abis)
        mm = [n for n in z.namelist() if 'mmkv' in n.lower()]
        log('mmkv entries: %s' % mm[:5])

with open(os.path.join(DL, 'probe6_out.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE', len(out), 'sections')