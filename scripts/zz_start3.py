# -*- coding: utf-8 -*-
"""resolve launcher activity, start via monkey, watch pid + targeted logcat"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def adb(args, timeout=90):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. resolve launcher
rc, out, err = adb(['shell', 'cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan'])
print('resolve:', out.strip())

# 2. try monkey launch
rc, out, err = adb(['shell', 'monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1'])
print('monkey:', out.strip()[:200])

# watch pid stable for 40s
t0 = time.time()
seen = {}
while time.time() - t0 < 40:
    time.sleep(2)
    rc, out, err = adb(['shell', 'pidof com.wuba.zhuanzhuan'])
    p = out.strip()
    if p:
        seen[p] = time.time() - t0
    print('t+%.0f pid=%s' % (time.time()-t0, p or '(none)'))
print('seen map:', seen)

# 3. capture logcat during run with process records only
adb(['logcat', '-c'])
time.sleep(1)
rc, out, err = adb(['shell', 'am start -S -n com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
print('am -S:', out.strip()[:200])
t0 = time.time()
while time.time() - t0 < 20:
    time.sleep(2)
    rc, out, err = adb(['shell', 'pidof com.wuba.zhuanzhuan'])
    p = out.strip()
    print('t+%.0f pid=%s' % (time.time()-t0, p or '(none)'))
    if p:
        proctime = time.time() - t0
        break

rc, out, err = adb(['logcat', '-d'])
lines = out.splitlines()
# filter meaningful
keep = []
for l in lines:
    ll = l.lower()
    if any(k in ll for k in ['am_proc', 'am_crash', 'am_kill', 'am_anr', 'am_fatal', 'start proc',
                             'zhuanzhuan', 'wuba', 'fatal exception', 'process killed', 'force stopping',
                             'died', 'mondrian', 'libhoudini', 'houdini', 'denied', 'dlopen', 'soinfo',
                             'not found', 'no such', 'unable', 'unsatisfiedlink', 'exception']):
        keep.append(l)
print()
print('=== process logcat (%d) ===' % len(keep))
for l in keep[-80:]:
    print(l[:250])