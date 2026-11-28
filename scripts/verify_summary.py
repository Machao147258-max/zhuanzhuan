import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\MuMuPlayer\nx_main\adb.exe'
def adb(addr, *args):
    r = subprocess.run([ADB, '-s', addr, 'shell', *args], capture_output=True, text=False, timeout=60)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

for addr, name in [('127.0.0.1:16416','测试-2'), ('127.0.0.1:16448','测试'), ('127.0.0.1:16480','测试-1')]:
    model = adb(addr, 'getprop ro.product.model').strip().splitlines()[0] if adb(addr, 'getprop ro.product.model').strip() else '?'
    brand = adb(addr, 'getprop ro.product.brand').strip().splitlines()[0] if adb(addr, 'getprop ro.product.brand').strip() else '?'
    tag = adb(addr, 'cat /sdcard/emulator_tag.txt 2>/dev/null').strip().splitlines()[0] if adb(addr, 'cat /sdcard/emulator_tag.txt 2>/dev/null').strip() else '?'
    fprint = adb(addr, 'getprop ro.build.fingerprint').strip().splitlines()[0][:80] if adb(addr, 'getprop ro.build.fingerprint').strip() else '?'
    pkgs = [l for l in adb(addr, 'pm list packages -3').splitlines() if l.startswith('package:')]
    print(f'== {name} ({addr}) ==')
    print(f'  model={model} brand={brand} fingerprint={fprint}')
    print(f'  tag={tag} pkg_count={len(pkgs)}')
    frida = adb(addr, 'ps -A -o NAME 2>/dev/null | grep -i frida')
    print(f'  frida_running={"YES" if frida.strip() else "NO"}')
    print()