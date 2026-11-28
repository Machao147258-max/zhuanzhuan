# -*- coding: utf-8 -*-
"""fix int params -> java.lang.Integer for JumpToLoginActivity hooks (keep one log alias), push, restart, tap login, harvest"""
import subprocess, sys, io, os, json, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
cfg = os.path.join(DL, 'zz_cfg_utf8.json')

def sh(args, t=60):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def adb(cmd, t=60):
    return sh([ADB, '-s', D, 'shell', cmd], t)

out = []
log = out.append

data = json.load(open(cfg, encoding='utf-8-sig'))
hooks = data['targets']['com.wuba.zhuanzhuan']['hooks']

# rewrite: for LoginActivity JumpToLoginActivity entries, replace params int -> java.lang.Integer
changed = 0
for h in hooks:
    if h.get('className') == 'com.zhuanzhuan.login.page.LoginActivity' and h.get('methodName') == 'JumpToLoginActivity':
        ps = h.get('params') or []
        nps = [p.replace('int', 'java.lang.Integer') for p in ps]
        if nps != ps:
            h['params'] = nps
            changed += 1
            log('rewrote %s#JumpToLoginActivity params=%s action=%s' % (h['className'], nps, h.get('action')))
log('rewrote %d entries' % changed)

raw = json.dumps(data, ensure_ascii=False, indent=2)
open(cfg, 'w', encoding='utf-8', newline='\n').write(raw)
json.load(open(cfg, encoding='utf-8'))
log('config saved, %d hooks' % len(hooks))

adb('logcat -c')
adb('am force-stop com.wuba.zhuanzhuan')
log(sh([ADB, '-s', D, 'push', cfg, '/data/local/tmp/lsp_universal/config.json']).strip())
time.sleep(2)
la = adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan').strip().splitlines()
launcher = la[-1].strip() if la else 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'
log('launcher: ' + launcher)
log(adb('am start -n ' + launcher).strip())
time.sleep(12)

f = ''
for i in range(10):
    f = adb('dumpsys activity activities | grep topResumedActivity | head -1').strip()
    log('wait %02d: %s' % (i*5, f))
    if 'MainActivity' in f:
        break
    time.sleep(5)
log('pid: ' + adb('pidof com.wuba.zhuanzhuan').strip())

# tap login
log('dump rc: ' + str(subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/uiz.xml'], capture_output=True, timeout=60).returncode))
u = adb('cat /data/local/tmp/uiz.xml 2>/dev/null')
m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups()); cx, cy = (x1+x2)//2, (y1+y2)//2
    log('tap login (%d,%d)' % (cx, cy))
    subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
    time.sleep(8)
    log('after tap: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())
else:
    log('login btn NOT FOUND; texts sample:')
    for mm in re.finditer(r'text="([^"]{2,30})"', u[:10000]):
        log('  %r' % mm.group(1))

# harvest registration + runtime
log('=== LSP-U registration (JumpToLogin) ===')
l = adb('logcat -d -t 2000 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    ll = ln[:300]
    if 'JumpToLogin' in ll or 'param class' in ll or 'generic installed' in ll or 'FAILED' in ll:
        log(ll); cnt += 1
        if cnt > 40: break
log('=== runtime: login path ===')
cnt = 0
for ln in l.splitlines():
    ll = ln[:300]
    if any(k in ll for k in ['startActivity', 'onCreate', 'onResume', 'jumpToLogin', 'LoginActivity', 'Intent{', 'cmp=']):
        log(ll); cnt += 1
        if cnt > 60: break

with open(os.path.join(DL, 'test2_observe3.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')