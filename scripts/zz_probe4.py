# -*- coding: utf-8 -*-
"""test-1 127.0.0.1:7555: adb root restore + zhuanzhuan native reality"""
import subprocess, sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:7555'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=60):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def run(args, t=300):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

log('=== adb root ===')
r = run([ADB, '-s', D, 'root'], 30); log(r)
time.sleep(3)
run([ADB, '-s', D, 'wait-for-device'], 30)
log('id:' + p('id'))

log('=== zhuanzhuan apk lib structure ===')
paths = p('pm path com.wuba.zhuanzhuan').strip()
log(paths)
ap = paths.splitlines()[0].split(':',1)[1]
log('APK: ' + ap)
log('unzip lib listing:')
log(p('unzip -l %s 2>/dev/null | grep -E "lib/|split" | head -60' % ap))
log('=== split APKs? ===')
log(p('ls -la %s' % '/'.join(ap.split('/')[:-1])))

log('=== launch zhuanzhuan ===')
p('logcat -c')
log(p('monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1'))
time.sleep(10)
pid = p('pidof com.wuba.zhuanzhuan').strip()
log('pid=' + pid)
if pid:
    log('=== native maps (app lib) ===')
    log(p('grep -E "/data/app/.*zhuanzhuan.*/lib|/lib/|libc.so|libart" /proc/%s/maps 2>/dev/null | sort -u | head -50' % pid))
    log('=== exe & cwd ===')
    log(p('ls -la /proc/%s/exe; cat /proc/%s/comm' % (pid, pid)))
    log('=== abi of process binary ===')
    log(p('od -A x -t x1z -N 20 /proc/%s/exe 2>/dev/null' % pid))

log('=== 58 pm path again ===')
log(p('pm path com.wuba'))

log('=== ksu after reboot ===')
log(p('ls -la /data/adb/ksu/ 2>/dev/null; ls -la /data/adb/ksu/bin/ 2>/dev/null'))

with open(os.path.join(DL, 'probe4_out.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE', len(out), 'sections')