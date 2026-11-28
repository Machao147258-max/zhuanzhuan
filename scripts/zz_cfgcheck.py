# -*- coding: utf-8 -*-
"""check local config hook list + device config sync state"""
import json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
D = '127.0.0.1:16416'
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
cfg = os.path.join(DL, 'zz_cfg_utf8.json')

data = json.load(open(cfg, encoding='utf-8-sig'))
hooks = data['targets']['com.wuba.zhuanzhuan']['hooks']
print('LOCAL total hooks: %d' % len(hooks))
for i, h in enumerate(hooks):
    print(' [%d] %s#%s params=%s action=%s' % (i, h.get('className'), h.get('methodName'), h.get('params'), h.get('action')))

# device side
import subprocess
r = subprocess.run([ADB, '-s', D, 'shell', 'cat /data/local/tmp/lsp_universal/config.json'], capture_output=True, timeout=30)
dev = r.stdout.decode('utf-8', errors='replace')
try:
    ddata = json.loads(dev)
    print('DEVICE total hooks: %d' % len(ddata['targets']['com.wuba.zhuanzhuan']['hooks']))
    for i, h in enumerate(ddata['targets']['com.wuba.zhuanzhuan']['hooks']):
        print(' [%d] %s#%s params=%s action=%s' % (i, h.get('className'), h.get('methodName'), h.get('params'), h.get('action')))
except Exception as e:
    print('device config parse fail: %s' % e)
    print(dev[:600])

# md5 compare
import hashlib
local_raw = open(cfg, 'rb').read()
dev_raw = dev.encode('utf-8', errors='replace')
print('local md5: %s' % hashlib.md5(local_raw).hexdigest())
print('dev md5:   %s' % hashlib.md5(dev_raw).hexdigest())