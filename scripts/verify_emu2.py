import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'

def adb(addr, *args):
    r = subprocess.run([ADB, '-s', addr, 'shell', *args], capture_output=True, text=False, timeout=60)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# 1) 16448 build.prop 原始指纹（绕过 shell 引号：直接 cat 整文件在本机过滤）
raw = adb('127.0.0.1:16448', 'cat /system/build.prop; echo ===VENDOR===; cat /vendor/build.prop; echo ===PRODUCT===; cat /product/build.prop')
import re
for line in raw.splitlines():
    l = line.strip()
    if re.search(r'ro\.product\.(model|brand|manufacturer|device|name|marketname)', l) or 'fingerprint' in l.lower():
        print(l)
print('=== grep resetprop scripts ===')
print(adb('127.0.0.1:16448', 'su -c "ls -la /data/adb/service.d/ 2>/dev/null; echo ---; cat /data/adb/service.d/*.sh 2>/dev/null | head -60; echo ---PFD---; cat /data/adb/post-fs-data.sh 2>/dev/null | head -40"'))

# 2) 16416 frida-server 版本与当前运行
print('=== 16416 frida version ===')
print(adb('127.0.0.1:16416', '/data/local/tmp/frida-server --version 2>&1 | head -2'))
print('=== 16416 frida running? ===')
print(adb('127.0.0.1:16416', 'ps -A -o PID,NAME | grep -i frida; echo RC=$?'))

# 3) 16416 / 16448 / 16480 三方 getprop 汇总 + tag
for addr, name in [('127.0.0.1:16416','TEST-2'), ('127.0.0.1:16448','TEST'), ('127.0.0.1:16480','TEST-1')]:
    out = adb(addr, 'getprop ro.product.model; getprop ro.product.brand; cat /sdcard/emulator_tag.txt 2>/dev/null')
    print(f'--- {name} {addr} ---')
    print(out)