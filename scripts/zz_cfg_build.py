# -*- coding: utf-8 -*-
"""build new config.json (utf-16le) with zhitong target appended"""
import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_cfg_dev_utf8.json'
dst = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\config_new.json'
cfg = json.loads(open(src, encoding='utf-8-sig').read())

zhitong = {
    "enabled": True,
    "hooks": [
        {"type": "generic", "className": "android.app.Dialog", "methodName": "show", "action": "log"},
        {"type": "generic", "className": "android.app.AlertDialog", "methodName": "show", "action": "log"},
        {"type": "generic", "className": "androidx.appcompat.app.AlertDialog", "methodName": "show", "action": "log"},
        {"type": "generic", "className": "android.widget.Toast", "methodName": "show", "action": "log"},
        {"type": "net_capture"}
    ]
}
cfg['targets']['net.unitepower.zhitong'] = zhitong
data = json.dumps(cfg, ensure_ascii=False, indent=2)
with open(dst, 'w', encoding='utf-16le') as f:
    f.write('\ufeff' + data)
print('targets:', list(cfg['targets'].keys()))
print('written utf-16le bytes:', len(('\ufeff' + data).encode('utf-16le')))