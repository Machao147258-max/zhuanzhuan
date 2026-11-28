import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\config_16480.json'
d = json.load(open(p, encoding='utf-8'))
zz = {
    "enabled": True,
    "hooks": [
        {"type": "network_capture", "enabled": True, "action": "log"},
        {"type": "fresco_bypass", "enabled": True, "action": "log"},
        {"type": "sign_bypass", "enabled": True, "action": "log"}
    ]
}
d['targets']['com.wuba.zhuanzhuan'] = zz
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('targets now:', list(d['targets'].keys()))
print('zz hooks:', [h['type'] for h in d['targets']['com.wuba.zhuanzhuan']['hooks']])