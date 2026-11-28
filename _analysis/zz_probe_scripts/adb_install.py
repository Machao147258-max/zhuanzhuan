import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
def sh(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
print('== install (may take minutes) ==')
t0 = time.time()
# -r replace, -g grant all runtime permissions
r = sh('install', '-r', '-g', APK, timeout=600)
print('install done in %.0fs:' % (time.time()-t0))
print(r[-500:])
print('== verify ==')
print([l for l in sh('shell', 'pm', 'list', 'packages').splitlines() if 'zhuanzhuan' in l.lower()])