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

# UI dump to see current screen
print('--- UI dump ---')
u = adb('uiautomator', 'dump', '/data/local/tmp/ui.xml')
print(u.strip()[:100])
uix = adb('cat', '/data/local/tmp/ui.xml')
print('uix bytes:', len(uix))
# find clickable elements
import re
btns = re.findall(r'text="([^"]{1,30})"[^>]*?class="([^"]*)"[^>]*?bounds="(\[[^\]]*\])"', uix)
for t, c, b in btns[:30]:
    print(f'text={t!r} class={c} bounds={b}')
# also resource-id
rids = re.findall(r'resource-id="([^"]+)"[^>]*?text="([^"]{1,20})"[^>]*?bounds="(\[[^\]]*\])"', uix)
for r_, t, b in rids[:20]:
    print(f'rid={r_} text={t!r} bounds={b}')