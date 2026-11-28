# -*- coding: utf-8 -*-
"""verify device config + start zhitong properly, harvest new prefs plaintext"""
import subprocess, sys, io, os, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=90):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

# 1. local v3 cfg exists?
p3 = os.path.join(DL, 'zz_cfg_v3_dual.json')
log('local v3 exists: %s' % os.path.exists(p3))

# 2. device config head (check BOM / content)
log('=== device config (first 60 lines) ===')
log(adb('head -c 3000 /data/local/tmp/lsp_universal/config.json'))

# 3. re-push v3 to be safe (binary, no bom)
r = subprocess.run([ADB, '-s', D, 'push', p3, '/data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=60)
log('push rc=%d' % r.returncode)

# 4. resolve main activity
log('=== resolve activity ===')
log(adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER net.unitepower.zhitong'))

# 5. clear log file to measure fresh harvest
adb('rm -f /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt')

# 6. start
log('=== am start ===')
log(adb('am start -n net.unitepower.zhitong/.ui.SplashActivity 2>&1 || am start $(cmd package resolve-activity --brief -c android.intent.category.LAUNCHER net.unitepower.zhitong | tail -1) 2>&1', t=90))
time.sleep(15)

# 7. alive?
log('=== ps ===')
log(adb('ps -A | grep -a zhitong'))
log('=== top activity ===')
log(adb('dumpsys activity activities 2>&1 | grep -a topResumedActivity | head -2', t=60))

# 8. captured log fresh tail
log('=== captured fresh (head) ===')
log(adb('head -c 2000 /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt 2>&1'))

with open(os.path.join(DL, 'test18_start_utp.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')