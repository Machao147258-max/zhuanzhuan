import subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ADB = r"D:\MuMuPlayer\nx_main\adb.exe"
def sh(*args, timeout=60):
    try:
        r = subprocess.run([ADB, '-s', '127.0.0.1:7555'] + list(args), capture_output=True, timeout=timeout, encoding='utf-8', errors='replace')
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:
        return 'ERR: %s' % e
out = sh('shell', 'logcat', '-d', '-t', '500')
# 找关键行
keys = ['zhuanzhuan', 'okhttp', 'SSL', 'SecurityException', 'Signature', 'NetworkSecurityConfig', 'cleartext', 'Emulator', 'root', 'frida']
seen = set()
for l in out.splitlines():
    if 'zhuanzhuan' in l or 'zz' == l[:2]:
        ll = l.lower()
        if any(k.lower() in ll for k in ['exception', 'error', 'ssl', 'signature', 'security', 'fail', 'denied', 'warn']):
            if l not in seen:
                seen.add(l)
                print(l[:220])
print('--- 最近500行中 zhuanzhuan 进程输出数 ---')
zz = [l for l in out.splitlines() if 'com.wuba.zhuanzhuan' in l]
print(len(zz))