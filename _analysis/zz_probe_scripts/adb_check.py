import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
def sh(*args):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=20, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
print('== connect ==')
print(sh('connect', '127.0.0.1:7555'))
print('== boot ==')
print(sh('shell', 'getprop', 'sys.boot_completed').strip())
print('== packages ==')
out = sh('shell', 'pm', 'list', 'packages')
print([l for l in out.splitlines() if 'zhuan' in l.lower() or 'wuba' in l.lower()])
print('== devices ==')
print(sh('devices'))