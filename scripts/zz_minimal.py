# -*- coding: utf-8 -*-
"""minimal stable config: Dialog mock + SignBypass + WebViewLoginHelper + Activity.startActivity log + LoginActivity.onCreate log.
restart, wait for MainActivity, tap login, harvest path"""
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

# keep ONLY working minimal set
keep_names = {
    ('android.app.Dialog', 'show'): 'mock',
    ('android.content.pm.Signature', 'toByteArray'): 'sign_bypass',
    ('com.zhuanzhuan.locallog.ZLogKeyChain', 'getCipherKey'): 'mock',
    ('com.zhuanzhuan.locallog.ZLogKeyChain', 'getMacKey'): 'mock',
    ('com.zhuanzhuan.locallog.ZLogConceal', 'c'): 'mock',
    ('com.zhuanzhuan.locallog.SystemNativeCryptoLibrary', 'a'): 'sign_bypass',
    ('com.zhuanzhuan.module.webview.abilityhelper.WebViewLoginHelper', 'jumpToLoginActivity'): 'log',
    ('android.app.Activity', 'startActivity'): 'log',
    ('com.zhuanzhuan.login.page.LoginActivity', 'onCreate'): 'log',
}
data = json.load(open(cfg, encoding='utf-8'))
hooks = data['targets']['com.wuba.zhuanzhuan']['hooks']
new_hooks = []
for h in hooks:
    key = (h.get('className'), h.get('methodName'))
    if key in keep_names:
        h['action'] = keep_names[key]
        new_hooks.append(h)
        log('keep: %s#%s %s' % (key[0], key[1], h['action']))
data['targets']['com.wuba.zhuanzhuan']['hooks'] = new_hooks
open(cfg, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=2))
log('config now %d hooks' % len(new_hooks))

adb('logcat -c')
adb('am force-stop com.wuba.zhuanzhuan')
log(sh([ADB, '-s', D, 'push', cfg, '/data/local/tmp/lsp_universal/config.json']).strip())
time.sleep(2)
la = adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan').strip().splitlines()
launcher = la[-1].strip() if la else 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'
log(adb('am start -n ' + launcher).strip())

f = ''
for i in range(14):
    time.sleep(5)
    f = adb('dumpsys activity activities | grep topResumedActivity | head -1').strip()
    log('wait %02d: %s' % (i*5, f))
    if 'MainActivity' in f:
        break
log('pid: ' + adb('pidof com.wuba.zhuanzhuan').strip())
log('proc: ' + adb('ps -A | grep zhuanzhuan | head -8').strip().replace('\n', ' | '))

# dump UI to locate login btn
u = ''
for i in range(3):
    rc = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/uix.xml'], capture_output=True, timeout=90).returncode
    log('dump try %d rc=%d' % (i, rc))
    u = adb('cat /data/local/tmp/uix.xml 2>/dev/null')
    if u.strip():
        break
    time.sleep(3)
m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups()); cx, cy = (x1+x2)//2, (y1+y2)//2
    log('tap login (%d,%d)' % (cx, cy))
    subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
else:
    log('login btn NOT FOUND; fallback (1217,2138)')
    subprocess.run([ADB, '-s', D, 'shell', 'input tap 1217 2138'], capture_output=True, timeout=60)
time.sleep(9)
log('after tap: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())

log('=== harvest ===')
l = adb('logcat -d -t 6000 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    ll = ln[:340]
    if any(k in ll for k in ['startActivity', 'onCreate', 'onResume', 'JumpToLogin', 'jumpToLogin', 'LoginHelper', 'LoginActivity', 'FAILED', 'Stack', 'Vector_', 'OK:']):
        log(ll); cnt += 1
        if cnt > 120: break
log('(total LSP lines %d, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_minimal.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')