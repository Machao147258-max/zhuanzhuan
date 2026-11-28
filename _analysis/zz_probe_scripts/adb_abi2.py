import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
def sh(*args, timeout=30):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
for p in ['ro.product.cpu.abilist','ro.product.cpu.abi','ro.enable.native.bridge.exec','ro.dalvik.vm.native.bridge','ro.dalvik.vm.isa.arm','ro.dalvik.vm.isa.arm64.variant','ro.dalvik.vm.isa.x86.variant']:
    print(p, '=', sh('shell','getprop',p).strip())