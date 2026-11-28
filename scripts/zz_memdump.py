# -*- coding: utf-8 -*-
"""1) dump utp process heap as root, search for sqlcipher PRAGMA key / db password strings
2) save full getString plaintext harvest as JSON
"""
import subprocess, sys, io, os, time, json, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(cmd, t=120):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

# find utp pid
ps = adb('ps -A | grep zhitong')
log('=== ps ===\n' + ps)
pids = [l.split()[1] for l in ps.splitlines() if 'zhitong' in l]
mainpid = pids[0] if pids else None
log('main pid: %s' % mainpid)

if mainpid:
    # maps overview
    log('=== maps (key segments) ===')
    maps = adb('cat /proc/%s/maps 2>&1' % mainpid, t=30)
    log(maps[:3000])
    # count anonymous / lib segments
    segs = [l for l in maps.splitlines() if l.strip()]
    log('total segments: %d' % len(segs))

with open(os.path.join(DL, 'test25_maps.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')