import subprocess, sys
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
def sh(addr, cmd):
    r = subprocess.run([ADB, '-s', addr, 'shell', cmd], capture_output=True, text=True, timeout=60)
    return r.stdout + r.stderr
def shh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
    return r.stdout + r.stderr

print('==== 16448 build.prop raw model ====')
print(shh(f'"{ADB}" -s 127.0.0.1:16448 shell "cat /system/build.prop 2>/dev/null | grep -iE \\"ro.product.(model|brand|manufacturer|device)\\" ; echo ---VENDOR---; cat /vendor/build.prop 2>/dev/null | grep -iE \\"ro.product.(model|brand|manufacturer|device)\\" ; echo ---PD---; cat /product/build.prop 2>/dev/null | grep -iE \\"ro.product.(model|brand)\\" "'))

print('==== 16448 inject scripts (ksu/init) ====')
print(shh(f'"{ADB}" -s 127.0.0.1:16448 shell "su -c \\"ls -la /data/adb/ksu/ 2>/dev/null; ls -la /data/adb/service.d/ 2>/dev/null; grep -rl resetprop /data/adb/ 2>/dev/null | head; post-fs-data.sh 2>/dev/null\\" "'))

print('==== 16416 frida files ====')
print(sh('127.0.0.1:16416', 'ls -la /data/local/tmp/ | grep -i frida; ls -la /data/data/ | grep -i frida; which frida-server'))

print('==== 16416 port listeners (raw) ====')
print(sh('127.0.0.1:16416', 'cat /proc/net/tcp6 | head -20'))

print('==== 16416 model & identity ====')
print(sh('127.0.0.1:16416', 'getprop ro.product.model; getprop ro.build.fingerprint; getprop ro.product.system.model'))