# -*- coding: utf-8 -*-
"""add LOG-mode hooks (non-blocking observation): Activity.startActivity(Intent), LoginActivity lifecycle, JumpToLoginActivity log alias.
Then push, restart, tap login, read logs to determine real entry path."""
import subprocess, sys, io, os, json, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
cfg = os.path.join(DL, 'zz_cfg_utf8.json')

def sh(cmd, t=60):
    r = subprocess.run(cmd, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def adb(cmd, t=60):
    return sh([ADB, '-s', D, 'shell', cmd], t)

out = []
log = out.append

data = json.load(open(cfg, encoding='utf-8-sig'))
hooks = data['targets']['com.wuba.zhuanzhuan']['hooks']
existing = {(h.get('className'), h.get('methodName'), tuple(h.get('params') or []), h.get('action')) for h in hooks}

new_hooks = [
    # observation: any Activity start (logs intent component)
    {"type": "generic", "className": "android.app.Activity",
     "methodName": "startActivity", "params": ["android.content.Intent"], "action": "log"},
    {"type": "generic", "className": "android.app.Activity",
     "methodName": "startActivityForResult", "params": ["android.content.Intent", "int"], "action": "log"},
    # observation: LoginActivity lifecycle
    {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity",
     "methodName": "onCreate", "params": ["android.os.Bundle"], "action": "log"},
    {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity",
     "methodName": "onResume", "action": "log"},
    # log the static jumps too (see if called at all)
    {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity",
     "methodName": "JumpToLoginActivity", "params": ["android.content.Context", "int"], "action": "log"},
]
added = 0
for h in new_hooks:
    k = (h['className'], h['methodName'], tuple(h.get('params') or []), h.get('action'))
    if k in existing:
        log('SKIP existing %s#%s %s %s' % (h['className'], h['methodName'], h.get('params'), h.get('action')))
        continue
    hooks.append(h)
    added += 1
log('added %d, total %d' % (added, len(hooks)))

raw = json.dumps(data, ensure_ascii=False, indent=2)
open(cfg, 'w', encoding='utf-8', newline='\n').write(raw)
log('config bytes: %d' % os.path.getsize(cfg))

# clear logcat + captured log for clean observations
adb('logcat -c')
# push + restart
log(sh([ADB, '-s', D, 'push', cfg, '/data/local/tmp/lsp_universal/config.json']).strip())
adb('rm -f /data/local/tmp/lsp_universal/logs/com.wuba.zhuanzhuan_captured.txt')
adb('am force-stop com.wuba.zhuanzhuan')
r = subprocess.run([ADB, '-s', D, 'shell', 'monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1'], capture_output=True, timeout=90)
log('monkey: ' + (r.stdout + r.stderr).decode('utf-8', errors='replace')[-120:])
time.sleep(10)
log('focus: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# wait MainActivity then tap 立即登录
for i in range(8):
    f = adb('dumpsys activity activities | grep topResumedActivity | head -1')
    if 'MainActivity' in f:
        break
    time.sleep(5)
log('focus2: ' + f.strip())

r = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/uix.xml'], capture_output=True, timeout=60)
log('dump rc: ' + str(r.returncode))
u = adb('cat /data/local/tmp/uix.xml 2>/dev/null')
m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups()); cx, cy = (x1+x2)//2, (y1+y2)//2
    log('tap login at (%d,%d)' % (cx, cy))
    subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
    time.sleep(7)
    log('after tap focus: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())
else:
    log('login btn not found')

log('=== LSP-U observation logs after tap ===')
l = adb('logcat -d -t 3000 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    if any(k in ln for k in ['startActivity', 'LoginActivity', 'JumpToLogin', 'Intent', 'component']):
        log(ln[:280]); cnt += 1
        if cnt > 60: break
log('(examined %d, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_observe.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')