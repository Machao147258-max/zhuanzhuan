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

time.sleep(20)
print('--- ps zz ---')
ps = adb('ps', '-A', '-o', 'PID,NAME')
print('\n'.join(l for l in ps.splitlines() if 'wuba' in l))
print('--- status tail ---')
print(adb('tail', '-25', '/data/local/tmp/lsp_universal/status.txt').strip())
print('--- captured log tail (lines) ---')
sz = adb('wc', '-l', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt').strip()
print('lines:', sz.split()[0])
print('--- captured last 12 lines ---')
print(adb('tail', '-12', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt').strip())