# -*- coding: utf-8 -*-
"""final health check after login-block: proc alive, no crash, top stable, copy config backup"""
import subprocess, sys, io, os, shutil, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append
log('pid: ' + adb('pidof com.wuba.zhuanzhuan').strip() or '(none)')
log('top: ' + adb('dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1').strip())
log('proc tree: ' + adb('ps -A 2>/dev/null | grep zhuanzhuan | head -6').replace('\n', ' | ')[:400])
cr = adb('logcat -d -t 300 2>/dev/null | grep -E "FATAL|AndroidRuntime.*zhuanzhuan|Process.*com.wuba.zhuanzhuan.*died" | tail -6')
log('crashes: ' + (cr.strip() or '(none)'))
# re-tap login once more to reconfirm block persists (app may have refreshed)
subprocess.run([ADB, '-s', D, 'shell', 'input tap 1217 2138'], capture_output=True, timeout=60)
time.sleep(6)
log('top after 2nd tap: ' + adb('dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1').strip())
log('pid after 2nd tap: ' + adb('pidof com.wuba.zhuanzhuan').strip())

# keep config backup in workspace
backup = os.path.join(DL, 'zz_cfg_final_login_block.json')
shutil.copyfile(os.path.join(DL, 'zz_cfg_v2.json'), backup)
log('config backup: ' + backup)
log(open(backup, encoding='utf-8').read()[:1500])
with open(os.path.join(DL, 'test2_block_final.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')