# -*- coding: utf-8 -*-
"""check frida ns server status + libsignLib loaded in zz process"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def run(args, timeout=60):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# find zz pid
out, err = run(['shell', 'pidof com.wuba.zhuanzhuan'])
pid = out.strip()
print('zz pid:', pid)

# check ns/frida processes
out, err = run(['shell', 'ps -A | grep -E "ns|frida"'])
print('frida procs:\n', out)

# check libsignLib in maps
out, err = run(['shell', 'grep -i sign /proc/%s/maps | head -20' % pid])
print('sign maps:\n', out)

# check port 45681 listening
out, err = run(['shell', 'cat /proc/net/tcp | grep -i B28F | head -3'])
print('port 45681 (hex B28F):\n', out)

# try frida connect via adb forward? check if ns alive at 45681
out, err = run(['shell', 'ls -la /data/local/tmp/x/'])
print('x dir:\n', out)