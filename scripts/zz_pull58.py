# -*- coding: utf-8 -*-
"""pull com.wuba APK from 16416, analyze lib ABIs; fresh crash log"""
import subprocess, sys, io, os, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
SER = '127.0.0.1:16416'

def p(d, cmd, t=90):
    r = subprocess.run([ADB, '-s', d, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def run(args, t=120):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== pm path com.wuba (on 16416) ===')
path = p(SER, 'pm path com.wuba').strip()
print(path)
paths = [l.split(':')[1] for l in path.splitlines() if ':' in l]
apk_local = None
for i, ap in enumerate(paths):
    local = os.path.join(DL, 'wuba58_%d.apk' % i)
    print('pull %s -> %s' % (ap, local))
    r = run([ADB, '-s', SER, 'pull', ap, local], 300)
    print(r[-300:])
    apk_local = local
    break  # first split only

if apk_local and os.path.exists(apk_local):
    z = zipfile.ZipFile(apk_local)
    libs = {}
    for n in z.namelist():
        if n.startswith('lib/') and n.endswith('.so'):
            parts = n.split('/')
            abi = parts[1] if len(parts) > 2 else '?'
            libs.setdefault(abi, []).append('/'.join(parts[2:]))
    print('=== lib ABIs in APK ===')
    for abi, files in libs.items():
        print('%s: %d files, e.g. %s' % (abi, len(files), ', '.join(files[:8])))
    # look for mmkv specifically
    print('=== mmkv locations ===')
    for abi, files in libs.items():
        mm = [f for f in files if 'mmkv' in f.lower()]
        if mm:
            print(abi, '->', mm)

print('=== fresh crash log on 16416 (com.wuba) ===')
out = p(SER, 'logcat -d -s AndroidRuntime:E 2>/dev/null | grep -B2 -A30 "com.wuba" | tail -80')
print(out if out.strip() else '(no com.wuba crash in recent buffer)')