# -*- coding: utf-8 -*-
"""append zhitong target to config.json with net_capture + dialog log hooks"""
import json, sys, io, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_dev.json'
dst = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\config_new.json'
# raw file is UTF-16LE (adb shell output); reload with utf-16
raw = open(src, 'rb').read()
text = None
for enc in ['utf-16-le', 'utf-8']:
    try:
        t = raw.decode(enc)
        if '"version"' in t:
            text = t
            break
    except Exception:
        continue
if text is None:
    # strip BOM/space garbage
    text = raw.decode('utf-8', errors='ignore').replace('\u0000', '')
cfg = json.loads(text)
print('loaded version', cfg.get('version'), 'targets:', list(cfg['targets'].keys()))

zhitong = {
    "enabled": True,
    "hooks": [
        {"type": "generic", "className": "android.app.Dialog", "methodName": "show", "action": "log"},
        {"type": "generic", "className": "android.app.AlertDialog", "methodName": "show", "action": "log"},
        {"type": "generic", "className": "android.widget.Toast", "methodName": "makeText", "params": ["android.content.Context", "java.lang.CharSequence", "int"], "action": "log"},
        {"type": "net_capture"}
    ]
}
cfg['targets']['net.unitepower.zhitong'] = zhitong
out = json.dumps(cfg, ensure_ascii=False, indent=2)
with open(dst, 'w', encoding='utf-8') as f:
    f.write(out)
print('written', dst, 'bytes', len(out.encode('utf-8')))
print('targets now:', list(cfg['targets'].keys()))