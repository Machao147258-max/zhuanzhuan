# -*- coding: utf-8 -*-
"""final login-block config v2:
- Activity#startActivity(Intent)  -> mock_intent fields=[LoginActivity]
- ContextWrapper#startActivity(Intent) -> mock_intent fields=[LoginActivity]
- WebViewLoginHelper#jumpToLoginActivity -> mock
- Dialog#show -> mock
- LoginActivity#onCreate -> log (observe whether still reached)
- keep sign bypass set
push, restart, tap login, harvest"""
import subprocess, sys, io, os, json, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
cfg = os.path.join(DL, 'zz_cfg_v2.json')

def sh(args, t=60):
    r = subprocess.run(args, capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

def adb(cmd, t=60):
    return subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t).stdout.decode('utf-8', errors='replace')

out = []
log = out.append

h = [
    {"type": "generic", "className": "android.app.Dialog", "methodName": "show", "params": [], "action": "mock"},
    {"type": "generic", "className": "android.app.Activity", "methodName": "startActivity", "params": ["android.content.Intent"], "action": "mock_intent", "fields": ["LoginActivity"]},
    {"type": "generic", "className": "android.content.ContextWrapper", "methodName": "startActivity", "params": ["android.content.Intent"], "action": "mock_intent", "fields": ["LoginActivity"]},
    {"type": "generic", "className": "com.zhuanzhuan.module.webview.abilityhelper.WebViewLoginHelper", "methodName": "jumpToLoginActivity", "params": ["java.lang.String"], "action": "mock"},
    {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity", "methodName": "onCreate", "params": ["android.os.Bundle"], "action": "log"},
    {"type": "generic", "className": "com.zhuanzhuan.login.page.LoginActivity", "methodName": "onResume", "params": [], "action": "log"},
    # sign bypass
    {"type": "generic", "className": "android.content.pm.Signature", "methodName": "toByteArray", "params": [], "action": "sign_bypass"},
    {"type": "generic", "className": "com.zhuanzhuan.locallog.ZLogKeyChain", "methodName": "getCipherKey", "params": [], "action": "mock"},
    {"type": "generic", "className": "com.zhuanzhuan.locallog.ZLogKeyChain", "methodName": "getMacKey", "params": [], "action": "mock"},
    {"type": "generic", "className": "com.zhuanzhuan.locallog.ZLogConceal", "methodName": "c", "params": [], "action": "mock"},
    {"type": "generic", "className": "com.zhuanzhuan.locallog.SystemNativeCryptoLibrary", "methodName": "a", "params": [], "action": "sign_bypass"},
]
data = {
    "version": 1,
    "global": {"log_to_logcat": True, "log_to_file": True, "log_dir": "/data/local/tmp/lsp_universal/logs"},
    "targets": {
        "com.wuba.zhuanzhuan": {"enabled": True, "hooks": h}
    }
}
open(cfg, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=2))
b = open(cfg, 'rb').read()
log('config bytes=%d BOM=%s' % (len(b), b[:3] == b'\xef\xbb\xbf'))

adb('logcat -c')
adb('am force-stop com.wuba.zhuanzhuan')
log('push: ' + sh([ADB, '-s', D, 'push', cfg, '/data/local/tmp/lsp_universal/config.json']).strip())
time.sleep(3)
log('status head: ' + adb('head -6 /data/local/tmp/lsp_universal/status.txt 2>/dev/null').replace('\n', ' | '))
la = adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan').strip().splitlines()
launcher = la[-1].strip() if la else 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'
log('launcher: ' + launcher)
log(adb('am start -n ' + launcher).strip())

f = ''
for i in range(16):
    time.sleep(5)
    f = adb('dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1').strip()
    log('wait %02d: %s' % (i*5, f))
    if 'MainActivity' in f:
        break
log('pid: ' + adb('pidof com.wuba.zhuanzhuan').strip())

# locate login btn via ui dump
u = ''
for i in range(3):
    rc = subprocess.run([ADB, '-s', D, 'shell', 'uiautomator dump /data/local/tmp/uix.xml'], capture_output=True, timeout=90).returncode
    log('dump try %d rc=%d' % (i, rc))
    u = adb('cat /data/local/tmp/uix.xml 2>/dev/null')
    if u.strip():
        break
    time.sleep(3)
m = re.search(r'text="立即登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u) or re.search(r'text="登录"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', u)
if m:
    x1, y1, x2, y2 = map(int, m.groups()); cx, cy = (x1+x2)//2, (y1+y2)//2
    log('tap login at (%d,%d)' % (cx, cy))
    subprocess.run([ADB, '-s', D, 'shell', 'input tap %d %d' % (cx, cy)], capture_output=True, timeout=60)
else:
    log('btn not found in UI dump, fallback tap (1217,2138)')
    subprocess.run([ADB, '-s', D, 'shell', 'input tap 1217 2138'], capture_output=True, timeout=60)
time.sleep(9)
log('after tap: ' + adb('dumpsys activity activities 2>/dev/null | grep topResumedActivity | head -1').strip())

log('=== LSP harvest ===')
l = adb('logcat -d -t 8000 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    ll = ln[:330]
    if any(k in ll for k in ['MOCK_INTENT', 'startActivity', 'onCreate', 'onResume', 'JumpToLogin', 'jumpToLogin', 'LoginActivity', 'FAILED', 'OK: registered', 'Stack', 'Vector_']):
        log(ll); cnt += 1
        if cnt > 140: break
log('(LSP total %d, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_block_v2.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')