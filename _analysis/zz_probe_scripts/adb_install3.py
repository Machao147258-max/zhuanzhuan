import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
OUT = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\zz_arm64_signed.apk"
def sh(*args, timeout=180):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
print('== install arm64 pack ==')
r = sh('install', '-r', '-g', OUT)
print(r[-400:])
print('== verify ==')
pkgs = [l for l in sh('shell', 'pm', 'list', 'packages').splitlines() if 'zhuanzhuan' in l.lower()]
print(pkgs)
if pkgs:
    pkg = pkgs[0].split(':')[-1]
    print('== launch ==')
    print(sh('shell', 'monkey', '-p', pkg, '-c', 'android.intent.category.LAUNCHER', '1')[-200:])
    time.sleep(15)
    print('== top activity ==')
    print(sh('shell', 'dumpsys', 'activity', 'activities')[:0] and sh('shell', 'dumpsys', 'window', '|', 'grep', 'mCurrentFocus'))