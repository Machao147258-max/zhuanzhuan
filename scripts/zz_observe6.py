# -*- coding: utf-8 -*-
"""append observation hooks (Context.startActivity / LoginHelper entries / Intent ctor), restart, tap login, harvest chain"""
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

data = json.load(open(cfg, encoding='utf-8'))
hooks = data['targets']['com.wuba.zhuanzhuan']['hooks']

extra = [
    {"type": "generic", "className": "android.content.Context", "methodName": "startActivity", "params": ["android.content.Intent"], "action": "log"},
    {"type": "generic", "className": "android.content.ContextWrapper", "methodName": "startActivity", "params": ["android.content.Intent"], "action": "log"},
    {"type": "generic", "className": "android.content.Intent", "methodName": "<init>", "params": ["android.content.Context", "java.lang.Class"], "action": "log"},
    {"type": "generic", "className": "com.wuba.zhuanzhuan.utils.LoginHelper", "methodName": "c", "params": ["androidx.fragment.app.Fragment"], "action": "log"},
    {"type": "generic", "className": "com.wuba.zhuanzhuan.utils.LoginHelper", "methodName": "b", "params": ["kotlin.jvm.functions.Function0"], "action": "log"},
    {"type": "generic", "className": "com.wuba.zhuanzhuan.utils.LoginHelper", "methodName": "a", "params": ["kotlin.jvm.functions.Function0"], "action": "log"},
    {"type": "generic", "className": "com.wuba.zhuanzhuan.utils.LoginHelper", "methodName": "jumpToLoginActivity", "params": ["android.content.Context"], "action": "log"},
    {"type": "generic", "className": "com.wuba.zhuanzhuan.utils.LoginHelper", "methodName": "jumpToLoginFinal", "action": "log"},
]
for e in extra:
    if not any(h.get('className') == e['className'] and h.get('methodName') == e['methodName'] and h.get('params') == e['params'] for h in hooks):
        hooks.append(e)
        log('added: %s#%s %s' % (e['className'], e['methodName'], e.get('params')))

open(cfg, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=2))
log('config now %d hooks' % len(hooks))

adb('logcat -c')
adb('am force-stop com.wuba.zhuanzhuan')
log(sh([ADB, '-s', D, 'push', cfg, '/data/local/tmp/lsp_universal/config.json']).strip())
time.sleep(2)
la = adb('cmd package resolve-activity --brief -c android.intent.category.LAUNCHER com.wuba.zhuanzhuan').strip().splitlines()
launcher = la[-1].strip() if la else 'com.wuba.zhuanzhuan/.presentation.view.activity.LaunchActivity'
log('launcher: ' + launcher)
log(adb('am start -n ' + launcher).strip())
time.sleep(14)
log('focus: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())

# tap login (fixed known coords)
subprocess.run([ADB, '-s', D, 'shell', 'input tap 1217 2138'], capture_output=True, timeout=60)
time.sleep(9)
log('after tap: ' + adb('dumpsys activity activities | grep topResumedActivity | head -1').strip())

log('=== runtime harvest ===')
l = adb('logcat -d -t 9000 -s LSP-U:*')
cnt = 0
for ln in l.splitlines():
    ll = ln[:340]
    if any(k in ll for k in ['startActivity', 'onCreate', 'onResume', 'JumpToLogin', 'jumpToLogin', 'LoginHelper', 'LoginActivity', 'Intent', 'FAILED', 'param class', 'Stack', 'Vector']):
        log(ll); cnt += 1
        if cnt > 150: break
log('(total LSP lines %d, hits %d)' % (len(l.splitlines()), cnt))

with open(os.path.join(DL, 'test2_observe6.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')