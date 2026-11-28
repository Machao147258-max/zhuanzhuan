# -*- coding: utf-8 -*-
"""restart frida ns server on 5556 + launch zz arm64 + verify + frida attach test"""
import subprocess, os, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
S = 'emulator-5556'

def run(args, timeout=90, shell=False):
    cmd = [ADB, '-s', S]
    if shell:
        cmd += ['shell'] + args
    else:
        cmd += args
    p = subprocess.run(cmd, capture_output=True, timeout=timeout)
    return p.returncode, (p.stdout or b'').decode('utf-8', 'ignore'), (p.stderr or b'').decode('utf-8', 'ignore')

# 1. start ns frida server (background)
rc, out, err = run(['shell', 'sh -c "nohup /data/local/tmp/x/ns -l 0.0.0.0:45681 >/data/local/tmp/x/ns.log 2>&1 &"'], shell=True)
print('start ns rc', rc, out, err)
time.sleep(3)

# 2. verify ns process + port
rc, out, err = run(['shell', 'ps -A | grep -w ns | head -3'])
print('ns proc:', out.strip() or 'NONE')

rc, out, err = run(['shell', 'cat /data/local/tmp/x/ns.log 2>/dev/null | head -5'])
print('ns log:', out.strip() or 'empty')

port_ok = False
rc, out, err = run(['shell', 'cat /proc/net/tcp | grep -i ":B28F" | head -3'])
if out.strip():
    port_ok = True
    print('port 45681 LISTEN: yes')
else:
    print('port 45681 LISTEN: NO')

# 3. adb forward 45681
rc, out, err = run(['forward', 'tcp:45681', 'tcp:45681'])
print('forward:', out.strip())

# 4. launch zz arm64
rc, out, err = run(['shell', 'am start -n com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'])
print('am start:', out.strip()[:200])
time.sleep(10)
rc, out, err = run(['shell', 'pidof com.wuba.zhuanzhuan'])
pid = out.strip()
print('zz pid:', pid)
if pid:
    rc, out, err = run(['shell', 'grep -i sign /proc/%s/maps | head -10' % pid])
    print('sign maps:', out.strip()[:800] or 'NO sign maps')

# 5. frida attach test via python
try:
    import frida
    dev = frida.get_device_manager().add_remote_device('127.0.0.1:45681')
    procs = dev.enumerate_processes()
    print('frida enumerated', len(procs), 'processes')
    zz = [p for p in procs if 'wuba' in (p.name or '').lower() or 'zhuanzhuan' in (p.name or '').lower()]
    print('wuba procs:', zz)
    if zz:
        sid = zz[0].pid
        print('attaching to', sid)
        session = dev.attach(sid)
        print('ATTACH OK')
        script = session.create_script("""'use strict';
rpc.exports = { ping: function(){ return 'pong-from-'+Process.arch; } };
""")
        script.load()
        print('rpc ping:', script.exports_sync.ping())
        script.unload()
        session.detach()
except Exception as e:
    print('frida ERR:', repr(e)[:300])