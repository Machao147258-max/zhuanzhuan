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

# wait boot
for i in range(20):
    b = adb('getprop', 'sys.boot_completed').strip()
    if b == '1':
        print(f'boot ok ~{i*5}s'); break
    time.sleep(5)
else:
    print('boot timeout')
print('abilist:', adb('getprop', 'ro.product.cpu.abilist').strip())
print('--- spawn service check ---')
print(adb('service', 'list').strip()[:200])
print('--- db file on device ---')
print(adb('ls', '-la', '/data/adb/lspd/config/modules_config.db').strip())