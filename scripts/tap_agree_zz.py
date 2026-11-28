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

print('tap 同意(1040,2077):', adb('input', 'tap', '1040', '2077').strip())
time.sleep(8)
print('tap again maybe:', adb('input', 'tap', '1040', '2077').strip())
time.sleep(10)
# check UI again
print(adb('uiautomator', 'dump', '/data/local/tmp/ui2.xml').strip()[:80])
print(adb('pull', '/data/local/tmp/ui2.xml', '/data/local/tmp/ui2.xml').strip()[:80])
import re
uix = adb('cat', '/data/local/tmp/ui2.xml')
print('uix len:', len(uix))
for m in re.finditer(r'text="([^"]{1,40})" resource-id="([^"]*)" class="([^"]*)"[^>]*?bounds="(\[[^\]]*\])"', uix):
    t, rid, c, b = m.groups()
    if t.strip():
        print(f'text={t!r} rid={rid} class={c} bounds={b}')
print('--- captured tail ---')
print(adb('tail', '-8', '/data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt').strip())