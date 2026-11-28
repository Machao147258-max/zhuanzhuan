# -*- coding: utf-8 -*-
"""dynamic harvest: critical prefs, sqlite dumps, secure files; push to workspace"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PD = os.path.join(DL, 'dynharvest')
os.makedirs(PD, exist_ok=True)

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

def pull(src, dst):
    subprocess.run([ADB, '-s', D, 'pull', src, dst], capture_output=True, timeout=300)

out = []
log = out.append

# 1. critical prefs
log('=== LoginInfo.xml ===')
log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/LoginInfo.xml 2>&1'))
log('=== com.wuba.zhuanzhuan_prefs.xml ===')
log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/com.wuba.zhuanzhuan_prefs.xml 2>&1')[:3500])
log('=== ssoconfigs.xml ===')
log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/ssoconfigs.xml 2>&1'))
log('=== ct_account_api_sdk.xml ===')
log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/ct_account_api_sdk.xml 2>&1'))
log('=== cl_jm_file.xml ===')
log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/cl_jm_file.xml 2>&1'))

# 2. secure files
for f in ['zzid.secure', 'configInfos.vo', 'launchAd.vo', 'profileInstalled']:
    log('=== files/%s ===' % f)
    log(adb('cat /data/data/com.wuba.zhuanzhuan/files/%s 2>&1' % f))
    pull('/data/data/com.wuba.zhuanzhuan/files/%s' % f, os.path.join(PD, f))

# 3. sqlite pull
for db in ['zhuanzhuan-db', 'cl_jm_database.db', 'wormhole.db', 'zhuan_mass.db', 'web_local_storage', 'elp_msg.db', 'privacy', '10000-imdb']:
    pull('/data/data/com.wuba.zhuanzhuan/databases/%s' % db, os.path.join(PD, db))
    log('pulled db: %s' % db)

# 4. unitepower prefs + edata
log('=== unitepower shared_prefs ===')
log(adb('ls -la /data/data/net.unitepower.zhitong/shared_prefs/ 2>&1 | head -25'))
log('=== unitepower .edata ===')
log(adb('cat /data/data/net.unitepower.zhitong/.edata 2>&1'))
pull('/data/data/net.unitepower.zhitong/.edata', os.path.join(PD, 'unitepower.edata'))
for f in adb('ls /data/data/net.unitepower.zhitong/shared_prefs/ 2>/dev/null').split():
    c = adb('cat /data/data/net.unitepower.zhitong/shared_prefs/%s 2>/dev/null' % f)
    if c and len(c) < 2500:
        if any(k in c.lower() for k in ['token','user','pass','key','secret','uid','imei','cookie','session']):
            out.append('--- %s ---\n%s' % (f, c))
pull('/data/data/net.unitepower.zhitong/shared_prefs', os.path.join(PD, 'utp_prefs'), )

# 5. databases sqlite schema quick (via sqlite3 if available)
log('=== sqlite3 availability ===')
log(adb('which sqlite3 2>&1; sqlite3 --version 2>&1'))

with open(os.path.join(DL, 'test3_dyn_harvest.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE', len(out))