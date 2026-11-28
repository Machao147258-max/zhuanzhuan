# -*- coding: utf-8 -*-
"""push v5 config, restart zhitong, harvest: prefs all types + sqlite hooks"""
import subprocess, sys, io, os, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=120):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

# ensure connection
adb('echo ok')
cfg = os.path.join(DL, 'zz_cfg_v5_full.json')
data = open(cfg, 'rb').read()
assert b'\xef\xbb\xbf' not in data[:3], 'BOM present'
r = subprocess.run([ADB, '-s', D, 'push', cfg, '/data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=60)
print('push rc=%d' % r.returncode)

adb('rm -f /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt')
adb('logcat -c')
adb('am force-stop net.unitepower.zhitong')
time.sleep(2)
print('start: ' + adb('am start -n net.unitepower.zhitong/.login.SplashActivity 2>&1', t=60)[:150])
time.sleep(15)
# tap through permission dialogs if any + click login type area
adb('input keyevent KEYCODE_WAKEUP 2>&1')

time.sleep(8)
print('=== top ===')
print(adb('dumpsys activity activities 2>&1 | grep -a topResumedActivity | head -2', t=60))
print('=== ps ===')
print(adb('ps -A | grep -a zhitong'))

# logcat LSP registration + SQL hits
lc = adb('logcat -d -t 8000 2>&1 | grep -a -i -E "LSP_UNIVERSAL|registerHook|Hook.*(SharedPreferencesImpl|SQLite)|rawQuery|openDatabase|openOrCreate|getWritable|getReadable|FAILED|skip|cl_jm" | tail -80', t=120)
print('=== logcat hooks ===')
print(lc)

# captured file
r2 = subprocess.run([ADB, '-s', D, 'shell', 'wc -c /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt 2>&1'], capture_output=True, timeout=30)
print(r2.stdout.decode('utf-8','replace'))
cap = adb('cat /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt 2>&1', t=60)
open(os.path.join(DL, 'utp_captured_v5.txt'), 'w', encoding='utf-8', errors='replace').write(cap)
print('captured head 2000:')
print(cap[:2000])