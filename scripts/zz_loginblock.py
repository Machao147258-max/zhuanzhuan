# -*- coding: utf-8 -*-
"""append login-block hooks to zz config, push to device, restart app via monkey"""
import subprocess, sys, io, os, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
cfg = os.path.join(DL, 'zz_cfg_utf8.json')

def sh(cmd, t=60):
    r = subprocess.run(cmd, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# 1) read + add hooks
data = json.load(open(cfg, encoding='utf-8-sig'))
hooks = data['targets']['com.wuba.zhuanzhuan']['hooks']

# avoid dup
existing = {(h.get('className'), h.get('methodName'), tuple(h.get('params') or [])) for h in hooks}

new_hooks = [
    {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity",
     "methodName": "JumpToLoginActivity", "params": ["android.content.Context", "int"],
     "action": "mock", "mockReturnValue": "null", "mockReturnType": "null"},
    {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity",
     "methodName": "JumpToLoginActivity", "params": ["android.content.Context", "int", "int"],
     "action": "mock", "mockReturnValue": "null", "mockReturnType": "null"},
    {"type": "generic", "className": "com.zhuanzhuan.module.webview.abilityhelper.WebViewLoginHelper",
     "methodName": "jumpToLoginActivity", "params": ["java.lang.String"],
     "action": "mock", "mockReturnValue": "null", "mockReturnType": "null"},
]
added = 0
for h in new_hooks:
    k = (h['className'], h['methodName'], tuple(h.get('params') or []))
    if k in existing:
        print('SKIP existing:', k[0], k[1], k[2])
        continue
    hooks.append(h)
    added += 1
print('added hooks:', added, 'total hooks:', len(hooks))

# 2) write back as UTF-8 without BOM
raw = json.dumps(data, ensure_ascii=False, indent=2)
open(cfg, 'w', encoding='utf-8', newline='\n').write(raw)
print('wrote', cfg, 'bytes', os.path.getsize(cfg))

# 3) verify no BOM + valid json
b = open(cfg, 'rb').read(3)
print('BOM check:', 'HAS BOM!' if b == b'\xef\xbb\xbf' else 'no BOM OK')
json.load(open(cfg, encoding='utf-8'))
print('json re-parse OK')

# 4) push to device
print(sh([ADB, '-s', D, 'push', cfg, '/data/local/tmp/lsp_universal/config.json']))
# 5) verify on device
print(sh([ADB, '-s', D, 'shell', 'cat /data/local/tmp/lsp_universal/config.json | head -c 400']))
# 6) force-stop + restart
print('force-stop:', sh([ADB, '-s', D, 'shell', 'am force-stop com.wuba.zhuanzhuan']))
r = subprocess.run([ADB, '-s', D, 'shell', 'monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1'],
                   capture_output=True, timeout=90)
print('monkey:', (r.stdout + r.stderr).decode('utf-8', errors='replace')[-300:])
time.sleep(8)
out = sh([ADB, '-s', D, 'shell', 'dumpsys activity activities | grep -E "mResumedActivity|topResumedActivity" | head -3'])
print('focus:', out)
print('pid:', sh([ADB, '-s', D, 'shell', 'pidof com.wuba.zhuanzhuan']).strip())
print('DONE')