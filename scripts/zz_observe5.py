# -*- coding: utf-8 -*-
"""restart app with Integer config, capture install-time GenericHook results from beginning of captured log"""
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

# snapshot captured log size, then force-stop & restart
log('captured size before: ' + adb('ls -la /data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt').strip())
adb('logcat -c')
adb('am force-stop com.wuba.zhuanzhuan')
time.sleep(2)
la = adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan').strip().splitlines()
launcher = la[-1].strip() if la else 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'
log(adb('am start -n ' + launcher).strip())
time.sleep(14)
log('pid: ' + adb('pidof com.wuba.zhuanzhuan').strip())
log('focus: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# grep installation msgs from captured log (head segment since fresh restart appended at end... use tail with wide window)
log('=== install msgs (captured tail 200 lines filtered) ===')
cl = adb('tail -c 300000 /data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt 2>/dev/null | grep -a -E "GenericHook|\[OK\]|FAILED|installed" | tail -60')
for ln in cl.splitlines():
    log(ln[:300])

with open(os.path.join(DL, 'test2_observe5.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')