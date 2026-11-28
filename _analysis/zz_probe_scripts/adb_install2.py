import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
def sh(*args, timeout=120):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
print('== push ==')
print(sh('push', APK, '/data/local/tmp/zz.apk', timeout=300)[-200:])
print('== pm install --abi armeabi-v7a ==')
r = sh('shell', 'pm', 'install', '-r', '-g', '--abi', 'armeabi-v7a', '/data/local/tmp/zz.apk', timeout=300)
print(r[-300:])
print('== verify ==')
print([l for l in sh('shell', 'pm', 'list', 'packages').splitlines() if 'zhuanzhuan' in l.lower()])