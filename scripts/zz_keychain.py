# -*- coding: utf-8 -*-
"""read crypto.xml keychain prefs on device (zz + utp); dump raw bytes"""
import os, sys, io, subprocess, binascii
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

for pkg in ['com.wuba.zhuanzhuan', 'net.unitepower.zhitong']:
    log('===== %s =====' % pkg)
    log('--- prefs list (all) ---')
    log(adb('ls -la /data/data/%s/shared_prefs/ 2>&1' % pkg))
    log('--- crypto.xml ---')
    log(adb('cat /data/data/%s/shared_prefs/crypto.xml 2>&1' % pkg)[:800])
    log('--- find any non-encrypted xml (plain start) ---')
    for f in adb('ls /data/data/%s/shared_prefs/ 2>/dev/null' % pkg).split():
        head = adb('head -c 60 /data/data/%s/shared_prefs/%s 2>/dev/null | xxd -l 16' % (pkg, f))
        if head and ('3c 3f 78 6d 6c' in head or '3c 6d 61 70' in head):
            log('  PLAIN: %s' % f)
    log('--- edata ---')
    log(adb('cat /data/data/%s/.edata 2>&1' % pkg)[:400])

# grab full crypto.xml raw
for pkg, tag in [('com.wuba.zhuanzhuan', 'zz'), ('net.unitepower.zhitong', 'utp')]:
    r = subprocess.run([ADB, '-s', D, 'pull', '/data/data/%s/shared_prefs/crypto.xml' % pkg, os.path.join(DL, 'dynharvest', '%s_crypto.xml' % tag)], capture_output=True, timeout=120)
    log('pull %s crypto.xml rc=%d' % (tag, r.returncode))

with open(os.path.join(DL, 'test12_keychain.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')