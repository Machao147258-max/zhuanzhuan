import subprocess, sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
def sh(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
print('arch:', sh('shell', 'getprop', 'ro.product.cpu.abi').strip())
print('is64:', sh('shell', 'getprop', 'ro.product.cpu.abilist64').strip())