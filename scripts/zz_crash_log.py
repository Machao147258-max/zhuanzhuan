# -*- coding: utf-8 -*-
"""capture zz crash logs + monitor process survival"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def adb(args, timeout=90):
    # adb shell: pass full command as one string arg
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. full logcat dump of last 800 lines filtered
rc, out, err = adb(['logcat', '-d', '-t', '800'])
txt = out
lines = [l for l in txt.splitlines() if any(k in l.lower() for k in
         ['fatal', 'androidruntime', 'zhuanzhuan', 'wuba', 'am_proc', 'am_crash', 'signal', 'houdini', 'nativebridge', 'crash', 'exception', 'dlopen', 'soinfo'])]
print('=== filtered logcat (%d lines) ===' % len(lines))
for l in lines[-60:]:
    print(l[:260])

# 2. dropbox crash records
rc, out, err = adb(['ls', '-t', '/data/system/dropbox/' ' | head -12'])
print()
print('=== dropbox ===')
print(out.strip()[:600])

# 3. check native crash dir
rc, out, err = adb(['ls', '-t', '/data/tombstones/ | head -6'])
print('tombstones:', out.strip()[:300])

# 4. relaunch and watch survival + capture logcat around crash
adb(['logcat', '-c'])
rc, out, err = adb(['am', 'force-stop', 'com.wuba.zhuanzhuan'])
rc, out, err = adb(['am', 'start', '-n', 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
print()
print('launch rc:', out.strip()[:120])
t0 = time.time()
seen = set()
while time.time() - t0 < 25:
    rc, out, err = adb(['pidof', 'com.wuba.zhuanzhuan'])
    p = out.strip()
    if p and p not in seen:
        print('t+%.1f NEW pid %s' % (time.time()-t0, p))
        seen.add(p)
    if not seen:
        time.sleep(2)
print('pids seen:', seen)

# grab logcat right after death
rc, out, err = adb(['logcat', '-d', '-t', '300'])
lines = [l for l in out.splitlines() if any(k in l.lower() for k in
         ['fatal', 'crash', 'signal', 'died', 'killing', 'am_proc', 'am_kill', 'lowmemory', 'lmkd', 'zygote', 'houdini', 'fatal exception'])]
print()
print('=== crash-window logcat ===')
for l in lines[-50:]:
    print(l[:240])