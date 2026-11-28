import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = 'emulator-5556'
def adb(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
        return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')
    except Exception as e:
        return f'ERR {e}'

# wait for device online
for i in range(30):
    out = adb('getprop', 'sys.boot_completed').strip()
    if out == '1':
        print(f'boot_completed after ~{i*5}s')
        break
    time.sleep(5)
else:
    print('still not booted, last:', out)

print('=== abilist after zygote restart ===')
print(adb('getprop', 'ro.product.cpu.abilist'))
print('=== abilist32 ===')
print(adb('getprop', 'ro.product.cpu.abilist32'))
print('=== verify pm can see arm now ===')
print(adb('pm', 'list', 'packages', '-3', '|', 'head', '-12'))
print('=== frida still running? ===')
print(adb('ps', '-A', '|', 'grep', 'frida'))