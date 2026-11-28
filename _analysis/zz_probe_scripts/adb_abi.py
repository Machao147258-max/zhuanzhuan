import subprocess, sys, zipfile
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
z = zipfile.ZipFile(APK)
abis = set()
for n in z.namelist():
    if n.startswith('lib/'):
        parts = n.split('/')
        if len(parts) >= 2:
            abis.add(parts[1])
print('APK lib ABIs:', sorted(abis))
def sh(*args, timeout=30):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
print('== device abi ==')
out = sh('shell', 'getprop', 'ro.product.cpu.abilist')
print(out)
print('== houdini/nemulator ==')
for p in ['ro.dalvik.vm.native.bridge', 'ro.enable.native.bridge.exec', 'ro.dalvik.vm.isa.arm64.variant']:
    print(p, '=', sh('shell', 'getprop', p).strip())