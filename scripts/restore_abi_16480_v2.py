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

print('=== before ===')
print(adb('getprop', 'ro.product.cpu.abilist'))
print('=== resetprop (root direct) ===')
cmds = [
    '/data/adb/ksu/bin/resetprop ro.product.cpu.abilist "x86_64,arm64-v8a,x86,armeabi-v7a,armeabi"',
    '/data/adb/ksu/bin/resetprop ro.product.cpu.abilist32 "armeabi-v7a,armeabi"',
    '/data/adb/ksu/bin/resetprop ro.product.cpu.abilist64 "x86_64,arm64-v8a"',
]
for c in cmds:
    print(c.split()[0], '->', adb(c).strip())
print('=== verify now ===')
print(adb('getprop', 'ro.product.cpu.abilist'))
print('=== restart zygote ===')
print(adb('setprop', 'ctl.restart', 'zygote'))
for i in range(30):
    time.sleep(5)
    b = adb('getprop', 'sys.boot_completed').strip()
    if b == '1':
        print(f'boot completed ~{(i+1)*5}s')
        break
else:
    print('boot TIMEOUT')
print('=== abilist after boot ===')
print(adb('getprop', 'ro.product.cpu.abilist'))