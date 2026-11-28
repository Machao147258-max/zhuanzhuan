# -*- coding: utf-8 -*-
"""test-2: find app store / download channels for arm64 58 apk"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append
log('=== stores ===')
log(p('pm list packages | grep -iE "store|market|appstore|hiapk|wandou|yingyong|coolapk|ppzhushou|qihoo"'))
log('=== all -3 apps ===')
log(p('pm list packages -3'))
log('=== 58 remnants ===')
log(p('ls -la /data/app/*wuba* /data/user/0/com.wuba 2>&1 | head'))
log('=== local apk files on device ===')
log(p('find /sdcard /data/local/tmp -maxdepth 3 -iname "*.apk" 2>/dev/null | head -30'))
log('=== qihoo360 wallpapaer / market pkgs ===')
log(p('pm list packages | grep -iE "360|legu|wandou|dianwan|pkg"'))

with open(os.path.join(DL, 'test2_store.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')