# -*- coding: utf-8 -*-
"""utp assets structure + SharedPrefsBackedKeyChain.smali dump + device conceal keychain"""
import os, sys, io, subprocess, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
UD = os.path.join(DL, 'apks', 'utp_decode')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'

out = []
log = out.append

# 1. assets structure
log('=== utp assets (top 60) ===')
ad = os.path.join(UD, 'assets')
if os.path.isdir(ad):
    for e in sorted(os.listdir(ad))[:60]:
        p = os.path.join(ad, e)
        if os.path.isdir(p):
            n = sum(len(fs) for _,_,fs in os.walk(p) for f in fs)
            log('  [D] %-30s %d items' % (e, n))
        else:
            log('      %-30s %10d' % (e, os.path.getsize(p)))

# 2. read SharedPrefsBackedKeyChain.smali
log('=== SharedPrefsBackedKeyChain.smali ===')
p = os.path.join(UD, 'smali', 'com', 'facebook', 'android', 'crypto', 'keychain', 'SharedPrefsBackedKeyChain.smali')
if os.path.exists(p):
    log(open(p, encoding='utf-8', errors='replace').read()[:5000])

# 3. device: find conceal keychain prefs (crypto* / fbconceal*)
def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

log('=== device: zz crypto keychain prefs ===')
log(adb('ls -la /data/data/com.wuba.zhuanzhuan/shared_prefs/ 2>&1'))
log('--- conceal pref files sample ---')
for f in ['crypto', 'conceal', 'ZZSessionManager.xml', 'cl_jm_file.xml']:
    log('== %s ==' % f)
    log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/%s 2>&1' % f)[:1200])

log('=== device: utp conceal keychain ===')
log(adb('ls -la /data/data/net.unitepower.zhitong/shared_prefs/ 2>&1 | grep -i -E "crypt|conceal|key|fb|session" '))

with open(os.path.join(DL, 'test11_utp2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')