# -*- coding: utf-8 -*-
"""reconnect + verify utp running + harvest logcat"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def sh(a, t=60):
    return subprocess.run(a, capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace') + subprocess.run(a, capture_output=True, timeout=t).stderr.decode('utf-8', errors='replace')

def adb(cmd, t=90):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

log('connect: ' + sh([ADB, 'connect', '127.0.0.1:16416']))
log('devices: ' + sh([ADB, 'devices']))
log('pid utp: ' + adb('pidof net.unitepower.zhitong 2>&1').strip())
log('pid zz: ' + adb('pidof com.wuba.zhuanzhuan 2>&1').strip())

log('=== logcat filtered ===')
raw = adb('logcat -d -t 10000 2>&1', t=120)
log('total: %d' % len(raw.splitlines()))
kw = ['GenericHook', 'getString', 'HOOK', 'MOCK', 'LSP', 'register', 'FAILED', 'param', 'zhitong']
hit = [l for l in raw.splitlines() if any(k.lower() in l.lower() for k in kw)]
log('hits: %d' % len(hit))
log('\n'.join(hit[-400:]))

# trigger prefs read: tap / relaunch utp UI
log('relaunch utp to trigger prefs reads')
adb('am force-stop net.unitepower.zhitong')
time.sleep(1)
log('monkey: ' + adb('monkey -p net.unitepower.zhitong -c android.intent.category.LAUNCHER 1 2>&1', t=90)[:200])
time.sleep(10)
log('pid utp2: ' + adb('pidof net.unitepower.zhitong 2>&1').strip())

raw2 = adb('logcat -d -t 12000 2>&1', t=120)
kw2 = ['GenericHook', 'getString', 'HOOK', 'MOCK', 'register', 'FAILED', 'xposed', 'LSPosed']
hit2 = [l for l in raw2.splitlines() if any(k.lower() in l.lower() for k in kw2)]
log('post-relaunch hits: %d' % len(hit2))
log('\n'.join(hit2[-500:]))

with open(os.path.join(DL, 'test18_logcat2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')