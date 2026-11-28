import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = '127.0.0.1:16480'
def adb(*args, timeout=90):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'

print(adb('am', 'force-stop', 'com.wuba.zhuanzhuan').strip())
time.sleep(2)
print(adb('am', 'start', '-n', 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity').strip())
time.sleep(30)
print('--- ps ---')
ps = adb('ps', '-A', '-o', 'PID,NAME')
print('\n'.join(l for l in ps.splitlines() if 'wuba' in l))
print('--- status tail ---')
print(adb('tail', '-20', '/data/local/tmp/lsp_universal/status.txt').strip())
print('--- log lines ---')
print(adb('wc', '-l', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt').strip())
print('--- log tail 20 ---')
print(adb('tail', '-20', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt').strip())