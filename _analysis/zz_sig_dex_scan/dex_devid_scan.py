# -*- coding: utf-8 -*-
"""androguard 扫描 dex 字符串池: deviceId header 常量、AddHeadersInterceptor 相关。"""
import sys, os
sys.path.insert(0, r'F:\apk逆向,测试\转转')
os.chdir(r'F:\apk逆向,测试\转转')
sys.stdout.reconfigure(encoding='utf-8')

from androguard.core.apk import APK
from androguard.core.dex import DEX

DEX_DIR = r'F:\apk逆向,测试\转转\dex'
patterns = [
    'deviceid', 'deviceId', 'device_id', 'deviceID', 'DEVICEID',
    'devid', 'devId', 'dev-id', 'DEV_ID', 'dev_id',
    'x-device', 'device-no', 'device_no',
    'ZHUANZHUAN_UNIQUE_ID', 'INCOGNITO_DEVICE_ID',
    'addDeviceId', 'DeviceId',
]
hits = {}
for fn in sorted(os.listdir(DEX_DIR)):
    if not fn.endswith('.dex'):
        continue
    p = os.path.join(DEX_DIR, fn)
    try:
        with open(p, 'rb') as f:
            d = DEX(f.read())
    except Exception as e:
        print(fn, 'ERR', e)
        continue
    for s in d.get_strings():
        for pat in patterns:
            if pat.lower() in s.lower():
                hits.setdefault(pat, []).append(f'{fn}: {s[:120]}')
                break
for pat, lst in hits.items():
    print('='*10, pat, f'({len(lst)})')
    for x in lst[:8]:
        print('  ', x)