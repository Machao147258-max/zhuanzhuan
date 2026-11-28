# -*- coding: utf-8 -*-
"""grant utp permissions, dismiss dialog, wait, harvest full captured plaintext"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=90):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

# grant all runtime perms
perms = adb('dumpsys package net.unitepower.zhitong 2>&1 | grep -a -o "android.permission.[A-Z_]*" | sort -u')
for p in perms.split():
    if p.strip():
        adb('pm grant net.unitepower.zhitong %s' % p)
log('granted perms')

# tap Allow on dialog (two common positions) then Enter fallback
for _ in range(4):
    adb('input tap 900 1600')
    time.sleep(0.6)
adb('input keyevent KEYCODE_ENTER')
time.sleep(3)
adb('input keyevent KEYCODE_BACK')
time.sleep(2)

# relaunch splash
log('am start: ' + adb('am start -n net.unitepower.zhitong/.login.SplashActivity 2>&1', t=60).strip()[:120])
time.sleep(20)

log('=== top activity ===')
log(adb('dumpsys activity activities 2>&1 | grep -a topResumedActivity | head -2', t=60))
log('=== ps ===')
log(adb('ps -A | grep -a zhitong'))

# pull full captured
log('=== captured size ===')
log(adb('wc -c /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt'))
r = subprocess.run([ADB, '-s', D, 'pull', '/data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt',
                    os.path.join(DL, 'utp_captured_v3.txt')], capture_output=True, timeout=120)
log('pull rc=%d' % r.returncode)

with open(os.path.join(DL, 'test19_grant.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')