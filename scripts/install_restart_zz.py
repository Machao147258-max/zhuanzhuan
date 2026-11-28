import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=180):
    try:
        r = subprocess.run([ADB, '-s', DEV, *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'

apk = r'D:\汇总\lsp模块\test\module_new_signed.apk'
# install
print('=== install ===')
print(adb('install', '-r', apk).strip()[:400])
print('=== force-stop zz ===')
adb('shell', 'am', 'force-stop', 'com.wuba.zhuanzhuan')
time.sleep(1)
# launch
print(adb('shell', 'am', 'start', '-n', 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity').strip()[:300])
time.sleep(3)
# check process & status
print('--- ps ---')
ps = adb('shell', 'ps', '-A', '-o', 'PID,NAME')
print('\n'.join(l for l in ps.splitlines() if 'wuba' in l))
print('--- status.txt tail ---')
print(adb('shell', 'cat', '/data/local/tmp/lsp_universal/status.txt').strip()[-800:])