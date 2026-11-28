# -*- coding: utf-8 -*-
"""retry prefs via su; verify pulled dbs locally"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PD = os.path.join(DL, 'dynharvest')

def adb(cmd, t=60, su=False):
    if su:
        cmd = 'su -c "%s"' % cmd.replace('"', '\\"')
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== whoami/root check ===')
log('id: ' + adb('id'))
log('su test: ' + adb('su -c id')[:120])

log('=== LoginInfo.xml via su ===')
log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/LoginInfo.xml', su=True))
for f in ['com.wuba.zhuanzhuan_prefs.xml', 'ssoconfigs.xml', 'ct_account_api_sdk.xml', 'cl_jm_file.xml', 'deviceInfo.xml', 'userInfoManager.xml']:
    log('=== %s ===' % f)
    log(adb('cat /data/data/com.wuba.zhuanzhuan/shared_prefs/%s 2>&1' % f, su=True)[:3000])

log('=== files ===')
for f in ['zzid.secure', 'configInfos.vo', 'launchAd.vo', 'profileInstalled', 'zz_update_info.vo', 'token.secure']:
    log('--- %s ---' % f)
    log(adb('cat /data/data/com.wuba.zhuanzhuan/files/%s 2>&1' % f, su=True)[:1500])

log('=== local pulled db sizes ===')
for dbf in sorted(os.listdir(PD)):
    p = os.path.join(PD, dbf)
    if os.path.isfile(p):
        log('%-24s %10d' % (dbf, os.path.getsize(p)))

with open(os.path.join(DL, 'test3_prefs_su.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')