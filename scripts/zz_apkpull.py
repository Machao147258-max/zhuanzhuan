# -*- coding: utf-8 -*-
"""dynamic+static kickoff: locate & pull APKs, dump app data dirs (prefs/db/keys)"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
os.makedirs(os.path.join(DL, 'apks'), exist_ok=True)

def adb(cmd, t=90):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

def sh(args, t=120):
    return subprocess.run(args, capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

for pkg in ['com.wuba.zhuanzhuan', 'net.unitepower.zhitong']:
    log('=== %s APK paths ===' % pkg)
    paths = adb('pm path %s' % pkg).strip().splitlines()
    for p in paths:
        ap = p.replace('package:', '').strip()
        log('  ' + ap)
        name = '%s_%d.apk' % (pkg.replace('.', '_'), len([x for x in os.listdir(os.path.join(DL,'apks')) if pkg.replace('.','_') in x]))
        dst = os.path.join(DL, 'apks', name)
        r = subprocess.run([ADB, '-s', D, 'pull', ap, dst], capture_output=True, timeout=300)
        log('  pull -> %s (%d bytes, rc=%d)' % (dst, os.path.getsize(dst) if os.path.exists(dst) else -1, r.returncode))

log('=== zhuanzhuan data dir (root) ===')
out.append(adb('ls -la /data/data/com.wuba.zhuanzhuan/ 2>&1 | head -40'))
log('=== shared_prefs ===')
out.append(adb('ls -la /data/data/com.wuba.zhuanzhuan/shared_prefs/ 2>&1 | head -30'))
log('=== databases ===')
out.append(adb('ls -la /data/data/com.wuba.zhuanzhuan/databases/ 2>&1 | head -40'))
log('=== files ===')
out.append(adb('ls -la /data/data/com.wuba.zhuanzhuan/files/ 2>&1 | head -40'))
log('=== unitepower data ===')
out.append(adb('ls -la /data/data/net.unitepower.zhitong/ 2>&1 | head -40'))

# secrets grabs: dump small prefs quickly
log('=== zhuanzhuan prefs samples ===')
for f in adb('ls /data/data/com.wuba.zhuanzhuan/shared_prefs/ 2>/dev/null').split():
    c = adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/%s 2>/dev/null' % f)
    if c and len(c) < 3000 and ('key' in c.lower() or 'token' in c.lower() or 'secret' in c.lower() or 'pass' in c.lower() or 'uid' in c.lower()):
        out.append('--- %s ---\n%s' % (f, c))

with open(os.path.join(DL, 'test3_pull.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')