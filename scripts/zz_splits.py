# -*- coding: utf-8 -*-
"""list all apk paths for zhuanzhuan, pull each split, scan for LoginActivity"""
import subprocess, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=40):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

raw = p('pm path com.wuba.zhuanzhuan')
log('=== all pm paths ===')
log(raw)

paths = [l.strip().replace('package:', '') for l in raw.splitlines() if l.strip().startswith('package:')]
log('paths count: %d' % len(paths))

def scan(fpath):
    data = open(fpath, 'rb').read()
    hits = []
    start = 0
    while True:
        i = data.find(b'LoginActivity', start)
        if i < 0:
            break
        lo = max(0, i - 40); hi = min(len(data), i + 60)
        s = ''.join(chr(b) if 32 <= b < 127 else ' ' for b in data[lo:hi]).strip()
        hits.append((i, s))
        start = i + 1
    return len(data), hits

for i, ap in enumerate(paths):
    name = 'zz_apk%d.apk' % i
    local = os.path.join(DL, name)
    log('=== pull %s -> %s ===' % (ap, name))
    r = subprocess.run([ADB, '-s', D, 'pull', ap, local], capture_output=True, timeout=600)
    log((r.stdout.decode('utf-8','replace') + r.stderr.decode('utf-8','replace')).strip())
    if os.path.exists(local) and os.path.getsize(local) > 0:
        try:
            size, hits = scan(local)
            log('size=%d LoginActivity hits=%d' % (size, len(hits)))
            for a, s in hits[:80]:
                log('  %10d | %s' % (a, s))
        except Exception as e:
            log('scan fail: %s' % e)
    else:
        log('pull failed/empty')

with open(os.path.join(DL, 'test2_loginsplits.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')