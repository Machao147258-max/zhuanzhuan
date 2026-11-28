# -*- coding: utf-8 -*-
"""re-pull dbs + structure apktool output + unitepower data"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
PD = os.path.join(DL, 'dynharvest')
os.makedirs(PD, exist_ok=True)

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

# ensure connection
log(adb('id').strip())
log('=== zhuanzhuan dbs ===')
dbs = adb('ls /data/data/com.wuba.zhuanzhuan/databases/ 2>&1').split()
for db in dbs:
    db = db.strip()
    if not db or db == 'ls:':
        continue
    src = '/data/data/com.wuba.zhuanzhuan/databases/%s' % db
    sz = adb('stat -c %%s %s 2>/dev/null' % src).strip()
    dst = os.path.join(PD, 'zz_' + db.replace('/', '_'))
    r = subprocess.run([ADB, '-s', D, 'pull', src, dst], capture_output=True, timeout=300)
    got = os.path.getsize(dst) if os.path.exists(dst) else -1
    log('%-30s rmt=%-10s local=%d rc=%d' % (db, sz, got, r.returncode))

log('=== unitepower dbs ===')
for db in adb('ls /data/data/net.unitepower.zhitong/databases/ 2>&1').split():
    db = db.strip()
    if not db or db == 'ls:':
        continue
    src = '/data/data/net.unitepower.zhitong/databases/%s' % db
    dst = os.path.join(PD, 'utp_' + db.replace('/', '_'))
    r = subprocess.run([ADB, '-s', D, 'pull', src, dst], capture_output=True, timeout=300)
    got = os.path.getsize(dst) if os.path.exists(dst) else -1
    log('%-30s local=%d rc=%d' % (db, got, r.returncode))

log('=== unitepower prefs ===')
for f in adb('ls /data/data/net.unitepower.zhitong/shared_prefs/ 2>/dev/null').split():
    c = adb('cat /data/data/net.unitepower.zhitong/shared_prefs/%s 2>/dev/null' % f)
    if c and len(c) < 1200:
        out.append('--- %s ---\n%s' % (f, c))

log('=== unitepower files ===')
out.append(adb('ls -la /data/data/net.unitepower.zhitong/files/ 2>&1 | head -25'))
log('=== edata ===')
log(adb('cat /data/data/net.unitepower.zhitong/.edata 2>&1')[:500])
log('=== zz files ls ===')
out.append(adb('ls -la /data/data/com.wuba.zhuanzhuan/files/ 2>&1 | head -35'))

log('=== apktool output top ===')
zd = os.path.join(DL, 'apks', 'zz_decode')
if os.path.isdir(zd):
    for entry in sorted(os.listdir(zd)):
        p = os.path.join(zd, entry)
        n = sum(len(f) for _,_,fs in os.walk(p) for f in fs) if os.path.isdir(p) else 1
        log('%-16s %10d' % (entry, n if os.path.isdir(p) else os.path.getsize(p)))
    log('smali dirs: ' + ', '.join([x for x in os.listdir(zd) if x.startswith('smali')])[:200])
    libs = os.path.join(zd, 'lib')
    if os.path.isdir(libs):
        for a in sorted(os.listdir(libs)):
            la = os.path.join(libs, a)
            log('lib/%s: %d files' % (a, len(os.listdir(la)) if os.path.isdir(la) else 0))
            if os.path.isdir(la):
                for name in sorted(os.listdir(la))[:40]:
                    log('   %s' % name)
else:
    log('DECODE NOT READY')

with open(os.path.join(DL, 'test3_structure.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')