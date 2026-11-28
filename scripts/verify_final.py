import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
def adb(addr, *args):
    r = subprocess.run([ADB, '-s', addr, 'shell', *args], capture_output=True, text=False, timeout=60)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== adb devices -l ===')
r = subprocess.run([ADB, 'devices', '-l'], capture_output=True, text=False, timeout=30)
print(r.stdout.decode('utf-8', errors='replace'))

print('=== 16416 frida files ===')
print(adb('127.0.0.1:16416', 'ls -la /data/local/tmp/ | grep -i frida'))
print('=== 16416 frida version (try run) ===')
print(adb('127.0.0.1:16416', '/data/local/tmp/frida-server --version 2>&1 | head -2'))

print('=== 16448 fingerprint full ===')
print(adb('127.0.0.1:16448', 'getprop ro.build.fingerprint; getprop ro.system.build.fingerprint; getprop ro.product.system.model'))
print('=== 16448 SDK ===')
print(adb('127.0.0.1:16448', 'getprop ro.build.version.sdk; getprop ro.build.version.release; getprop ro.product.cpu.abi'))