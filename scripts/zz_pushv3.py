# -*- coding: utf-8 -*-
"""push dual-target config, restart utp, dump logcat, harvest prefs plaintext"""
import subprocess, sys, io, os, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
CFG = os.path.join(DL, 'zz_cfg_v3_dual.json')

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

# sanity: JSON valid + no BOM before push
data = open(CFG, 'rb').read()
log('BOM: %s' % data[:3])
json.loads(data.decode('utf-8'))
log('JSON OK')

# push
r = subprocess.run([ADB, '-s', D, 'push', CFG, '/data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=60)
log('push rc=%d %s' % (r.returncode, r.stdout.decode('utf-8','replace')[:100]))
# verify device-side bytes
log('device head: ' + adb('head -c 20 /data/local/tmp/lsp_universal/config.json | xxd'))

# clear logcat
adb('logcat -c')

# restart utp
log('force-stop utp: ' + adb('am force-stop net.unitepower.zhitong').strip())
time.sleep(1)
log('resolve utp main: ' + adb('cmd package resolve-activity --brief net.unitepower.zhitong 2>&1').strip())
monkey = adb('monkey -p net.unitepower.zhitong -c android.intent.category.LAUNCHER 1 2>&1', t=90)
log('monkey: ' + monkey.strip()[:300])
time.sleep(12)

# also restart zhuanzhuan to re-apply (keep login block active)
adb('am force-stop com.wuba.zhuanzhuan')
time.sleep(1)
adb('monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1', t=90)
time.sleep(10)

# dump registration + any runtime logs
lc = adb('logcat -d -t 4000 2>&1 | grep -i -E "LSP|zhitong|unitepower|lsp_u" ', t=90)
out.append('=== logcat snapshot (lsp filter) ===')
out.append(lc[:6000])

with open(os.path.join(DL, 'test16_v3_push.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')