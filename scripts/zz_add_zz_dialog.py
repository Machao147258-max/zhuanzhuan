# -*- coding: utf-8 -*-
"""add Dialog.show mock to zhuanzhuan hooks, keep everything else; push; restart; verify"""
import subprocess, sys, io, os, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', D, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

out = []
log = out.append

cfg_path = os.path.join(DL, 'device_config.json')
cfg = json.load(open(cfg_path, 'r', encoding='utf-8'))
zz = cfg['targets']['com.wuba.zhuanzhuan']
zhooks = zz['hooks']

# insert dialog mock hooks right after the two log-only dialog hooks if present, else prepend
new_hooks = []
inserted = False
for h in zhooks:
    if h.get('type') == 'generic' and h.get('className') == 'android.app.Dialog' and h.get('methodName') == 'show':
        continue
    new_hooks.append(h)
# prepend the two mock hooks at top
mock_dialog = {"type": "generic", "className": "android.app.Dialog", "methodName": "show",
               "action": "mock", "mockReturnValue": "null", "mockReturnType": "null"}
mock_alert = {"type": "generic", "className": "android.app.AlertDialog", "methodName": "show",
              "action": "mock", "mockReturnValue": "null", "mockReturnType": "null"}
zz['hooks'] = [mock_dialog, mock_alert] + new_hooks

# also log androidx AlertDialog.show to see call stacks
zz['hooks'].append({"type": "generic", "className": "androidx.appcompat.app.AlertDialog", "methodName": "show", "action": "log"})

json_out = json.dumps(cfg, ensure_ascii=False, indent=2)
# ensure no BOM, utf-8
with open(cfg_path, 'w', encoding='utf-8') as f:
    f.write(json_out)
raw = open(cfg_path, 'rb').read()
log('cfg bytes=%d bom=%s' % (len(raw), raw[:3].hex()))

r = subprocess.run([ADB, '-s', D, 'push', cfg_path, '/data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=60)
log('push: ' + (r.stdout.decode('utf-8','replace') + r.stderr.decode('utf-8','replace')).strip())

# verify encoding on device via module's own loader check (pull back + json.loads should work)
r = subprocess.run([ADB, '-s', D, 'pull', '/data/local/tmp/lsp_universal/config.json', cfg_path], capture_output=True, timeout=60)
try:
    json.load(open(cfg_path, 'r', encoding='utf-8'))
    log('device cfg re-pull parse: OK')
except Exception as e:
    log('device cfg re-pull parse: FAIL %s' % e)

log('=== force-stop + relaunch zhuanzhuan ===')
p('logcat -c')
p('am force-stop com.wuba.zhuanzhuan')
time.sleep(2)
log(p('monkey -p com.wuba.zhuanzhuan -c android.intent.category.LAUNCHER 1'))
time.sleep(15)

log('=== zhuanzhuan alive? ===')
log('pid=' + p('pidof com.wuba.zhuanzhuan'))
log('=== lsp logs around dialog ===')
ll = p('logcat -d -s LSP-U:* 2>/dev/null | tail -40')
log(ll if ll.strip() else '(no LSP-U log)')
alll = p('logcat -d 2>/dev/null | grep -iE "MOCK|Dialog#show|AlertDialog#show|hook_ok|zhuanzhuan" | tail -40')
log(alll if alll.strip() else '(no matches)')

with open(os.path.join(DL, 'test2_zzdialog.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')