# -*- coding: utf-8 -*-
"""ensure ns frida server is up on 5556"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def adb(args, timeout=90):
    p = subprocess.run([ADB, '-s', S] + args, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# status
rc, out, err = adb(['shell', 'ps -A | grep -w ns'])
print('ns proc:', out.strip() or 'NONE')
rc, out, err = adb(['shell', 'cat /proc/net/tcp | grep -i ":B28F"'])
print('port45681-tcp4:', out.strip()[:200] or 'NO')

# kill stale then start fresh (proper quoting: one string)
adb(['shell', 'pkill -f /data/local/tmp/x/ns'])
time.sleep(1)
rc, out, err = adb(['shell', '/data/local/tmp/x/ns -l 0.0.0.0:45681 >/data/local/tmp/x/ns.log 2>&1 &'])
print('start rc', rc, out.strip(), err.strip()[:100])
time.sleep(4)
rc, out, err = adb(['shell', 'ps -A | grep -w ns'])
print('ns proc2:', out.strip() or 'NONE')
rc, out, err = adb(['shell', 'cat /proc/net/tcp | grep -i ":B28F"'])
print('port45681-tcp4:', out.strip()[:200] or 'NO')
rc, out, err = adb(['shell', 'cat /data/local/tmp/x/ns.log 2>/dev/null | head -10'])
print('ns.log:', out.strip()[:400] or '(empty)')

# ensure forward
rc, out, err = adb(['forward', 'tcp:45681', 'tcp:45681'])
print('forward:', out.strip())

# quick connectivity test from host
try:
    import socket
    s = socket.create_connection(('127.0.0.1', 45681), timeout=5)
    print('host->45681 CONNECT OK')
    s.close()
except Exception as e:
    print('host connect fail:', repr(e)[:120])