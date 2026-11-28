# -*- coding: utf-8 -*-
"""1) collect all LSP-U FAILED lines (which hooks failed registration)
   2) resolve zhuanzhuan launch activity and start app"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(args, t=60):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def adb(cmd, t=60):
    return sh([ADB, '-s', D, 'shell', cmd], t)

out = []
log = out.append

# 1) LSP-U FAILED lines (all time)
log('=== LSP-U FAILED/registered lines ===')
l = adb('logcat -d -s LSP-U:*')
for ln in l.splitlines():
    ll = ln[:280]
    if any(k in ll for k in ['FAILED', 'Failed', 'failed', 'error', 'Error', 'not found', 'GenericHook', 'register', 'Registered', 'OK']):
        log(ll)
log('---')

# 2) resolve launch activity
log('=== resolve launch ===')
log(adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan').strip())

# 3) start app explicitly
target = adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan').strip().splitlines()
if target:
    la = target[-1].strip()
    log('launch: ' + la)
    adb('logcat -c')
    log(adb('am start -n ' + la).strip())
    time.sleep(10)
    log('focus: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())
    log('pid: ' + adb('pidof com.wuba.zhuanzhuan').strip())

with open(os.path.join(DL, 'test2_failed.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')