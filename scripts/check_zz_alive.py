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

print('--- zz process ---')
ps = adb('ps', '-A', '-o', 'PID,NAME,PPID')
print('\n'.join(l for l in ps.splitlines() if 'wuba' in l))
print('--- top activity ---')
print(adb('dumpsys', 'activity', 'activities').strip()[:0] or '')
a = adb('dumpsys', 'activity', 'top')
import re
m = re.search(r'ACTIVITY ([\w./]+)', a)
print('top activity:', m.group(1) if m else '?')
print('--- crash buffer ---')
cr = adb('logcat', '-b', 'crash', '-d', '-t', '30')
print(cr[:1500])
print('--- captured tail 6 ---')
print(adb('tail', '-6', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt').strip())