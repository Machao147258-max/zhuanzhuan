# -*- coding: utf-8 -*-
"""add mock hook for RegisterLoginPresenter$1.onProcess402 to config.json, push, restart"""
import subprocess, sys, io, os, json, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def p(cmd, t=90):
    r = subprocess.run([ADB, '-s', SER, 'shell', cmd], capture_output=True, timeout=t)
    return r.stdout.decode('utf-8', errors='replace') + r.stderr.decode('utf-8', errors='replace')

# load current utf8 config
cfg_path = WS + r'\zz_cfg_utf8.json'
with open(cfg_path, encoding='utf-8') as f:
    cfg = json.load(f)

zh = cfg['targets']['net.unitepower.zhitong']
hooks = zh.setdefault('hooks', [])
print('existing zhitong hooks:', len(hooks))
for h in hooks:
    print(' ', json.dumps(h, ensure_ascii=False)[:200])

# candidate hook: mock onProcess402 (void) - block dialog
new_hook = {
    "type": "generic",
    "className": "net.unitepower.zhitong.login.presenter.RegisterLoginPresenter$1",
    "methodName": "onProcess402",
    "action": "mock",
    "mockReturnValue": "null",
    "mockReturnType": "null"
}
if not any(h.get('className') == new_hook['className'] and h.get('methodName') == new_hook['methodName'] for h in hooks):
    hooks.append(new_hook)
    print('APPENDED hook')

# save
with open(cfg_path, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(cfg, f, ensure_ascii=False, indent=2)
print('saved', cfg_path, os.path.getsize(cfg_path))

# push to device
r = subprocess.run([ADB, '-s', SER, 'push', cfg_path, '/data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=90)
print(r.stdout.decode('utf-8', errors='replace'), r.stderr.decode('utf-8', errors='replace'))

# force stop + restart
print('--- force-stop ---')
print(p('am force-stop net.unitepower.zhitong'))
time.sleep(2)
print('--- start ---')
print(p('monkey -p net.unitepower.zhitong -c android.intent.category.LAUNCHER 1'))
time.sleep(12)
print('--- status ---')
print(p('tail -6 /data/local/tmp/lsp_universal/status.txt'))