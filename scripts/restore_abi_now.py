import subprocess, sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
DEV = 'emulator-5556'
def adb(*args, timeout=60):
    r = subprocess.run([ADB, '-s', DEV, 'shell', *args], capture_output=True, text=False, timeout=timeout)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== ksu resetprop exists? ===')
print(adb('ls -la', '/data/adb/ksu/bin/resetprop', '2>&1'))
print('=== abilist now ===')
print(adb('getprop', 'ro.product.cpu.abilist'))
print('=== set abilist (incl armeabi-v7a) ===')
print(adb('su', '-c', '"', '/data/adb/ksu/bin/resetprop', 'ro.product.cpu.abilist', "'x86_64,arm64-v8a,x86,armeabi-v7a,armeabi'", ';', '/data/adb/ksu/bin/resetprop', 'ro.product.cpu.abilist32', "'armeabi-v7a,armeabi'", ';', '/data/adb/ksu/bin/resetprop', 'ro.product.cpu.abilist64', "'x86_64,arm64-v8a'", ';', 'echo', 'SET_DONE', '"', '2>&1'))
print('=== verify ===')
print(adb('getprop', 'ro.product.cpu.abilist'))
print('=== restart zygote ===')
print(adb('setprop', 'ctl.restart', 'zygote'))
print('waiting 20s for zygote...')
time.sleep(20)
print(adb('getprop', 'sys.boot_completed'))
print(adb('ps', '-A', '|', 'grep', '-E', 'zygote|system_server', '|', 'head', '-5'))