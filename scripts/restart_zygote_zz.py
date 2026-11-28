import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'
print(adb('setprop', 'ctl.restart', 'zygote').strip())
time.sleep(8)
# reconnect wait loop
for i in range(30):
    time.sleep(5)
    try:
        b = adb('getprop', 'sys.boot_completed').strip()
        if b == '1':
            print(f'boot ok ~{(i+1)*5}s'); break
    except Exception as e:
        print('wait', i, e)
else:
    print('timeout')
print('abilist:', adb('getprop', 'ro.product.cpu.abilist').strip())
# restart zz
print(adb('am', 'start', '-n', 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity').strip())
time.sleep(25)
ps = adb('ps', '-A', '-o', 'PID,NAME')
print('\n'.join(l for l in ps.splitlines() if 'wuba' in l or 'zhuan' in l))
print('--- status tail ---')
print(adb('tail', '-20', '/data/local/tmp/lsp_universal/status.txt').strip())