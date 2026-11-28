# -*- coding: utf-8 -*-
"""push v4 config, restart utp, harvest logcat SQL hooks + fresh captured; check SQLiteDatabase hook registration"""
import subprocess, sys, io, os, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=120):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

p4 = os.path.join(DL, 'zz_cfg_v4_sqlcipher.json')
json.loads(open(p4, 'rb').read().decode('utf-8'))
log('json ok')
r = subprocess.run([ADB, '-s', D, 'push', p4, '/data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=60)
log('push rc=%d' % r.returncode)

# fresh captured file
adb('rm -f /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt')
adb('logcat -c')

# kill and restart utp
adb('am force-stop net.unitepower.zhitong')
time.sleep(2)
log('start: ' + adb('am start -n net.unitepower.zhitong/.login.SplashActivity 2>&1', t=60).strip()[:150])
# fallback: launcher via monkey
monkey = adb('monkey -p net.unitepower.zhitong -c android.intent.category.LAUNCHER 1 2>&1', t=90)
log('monkey: ' + monkey.strip()[:120])
time.sleep(18)

log('=== top ===')
log(adb('dumpsys activity activities 2>&1 | grep -a topResumedActivity | head -2', t=60))
log('=== ps ===')
log(adb('ps -A | grep -a zhitong'))

# registration errors & hits in logcat
lc = adb('logcat -d -t 5000 2>&1 | grep -a -i -E "LSP_U|sqlite|rawQuery|openDatabase|openOrCreate|getWritable|Failed|skip|register" | tail -60', t=90)
log('=== logcat sql/db related ===')
log(lc)

# captured tail
log('=== captured (tail) ===')
r2 = subprocess.run([ADB, '-s', D, 'shell', 'wc -c /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt 2>&1'], capture_output=True, timeout=30)
log(r2.stdout.decode('utf-8','replace'))
log(adb('tail -c 3000 /data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt 2>&1'))

with open(os.path.join(DL, 'test26_v4_sql.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')