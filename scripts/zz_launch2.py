# -*- coding: utf-8 -*-
"""verify ns port, retry launch with longer wait + logcat"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def adb(args, timeout=120):
    p = subprocess.run([ADB, '-s', S, 'shell'] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# ns port again (it may have started listening by now)
rc, out, err = adb(['cat /proc/net/tcp | grep -i ":B28F" | head -3'])
print('port 45681:', 'LISTEN' if out.strip() else 'NO')
rc, out, err = adb(['cat /proc/net/tcp6 | grep -i ":B28F" | head -3'])
print('port6 45681:', out.strip()[:120] or 'NO')

# check ns listening on any port
rc, out, err = adb(['netstat -tlnp 2>/dev/null | head -20'])
print('netstat:', out.strip()[:500])

# clear logcat, launch, wait longer
rc, out, err = adb(['logcat -c'])
rc, out, err = adb(['am force-stop com.wuba.zhuanzhuan'])
rc, out, err = adb(['am start -n com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
print('start:', out.strip()[:160])
for i in range(6):
    time.sleep(5)
    rc, out, err = adb(['pidof com.wuba.zhuanzhuan'])
    pid = out.strip()
    print(f't+{(i+1)*5}s pid:', pid or '(none)')
    if pid:
        break

if pid:
    rc, out, err = adb(['grep -i sign /proc/%s/maps | head -12' % pid])
    print('sign maps:', out.strip()[:1500] or 'NO SIGN MAPS')
else:
    rc, out, err = adb(['logcat -d -t 300 | grep -iE "zhuanzhuan|wuba|FATAL|AndroidRuntime|am_proc" | tail -40'])
    print('logcat tail:')
    print(out.strip()[:3000] or '(empty)')