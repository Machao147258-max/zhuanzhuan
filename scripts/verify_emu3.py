import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
def adb(addr, *args):
    r = subprocess.run([ADB, '-s', addr, 'shell', *args], capture_output=True, text=False, timeout=60)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

print('=== 16448 all product props (source) ===')
print(adb('127.0.0.1:16448', 'getprop | grep -E "ro.product|ro.build.fingerprint|ro.vendor.product" | head -40'))
print('=== 16448 zn_cleanup.sh ===')
print(adb('127.0.0.1:16448', 'su -c "cat /data/adb/service.d/.zn_cleanup.sh"'))
print('=== 16448 running suspicious procs ===')
print(adb('127.0.0.1:16448', 'ps -A -o PID,NAME | grep -vE "^(root|system)" | head -50'))
print('=== 16448 resetprop now ===')
print(adb('127.0.0.1:16448', 'su -c "resetprop ro.product.model; resetprop ro.product.brand"'))