# -*- coding: utf-8 -*-
"""call zz update endpoints to obtain main app apk download url"""
import re, ssl, urllib.request, io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = 'Mozilla/5.0 (Linux; Android 15; HONOR SDY-AN00 Build/HONORSDY-AN00; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.0.0 Mobile Safari/537.36'
cookies = 'tk=A72EA6A41335D529078A7A2EBF342AD6; app_id=1; visit_id=27319b14e10d0'
wd = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

urls = [
    'https://app.zhuanzhuan.com/zz/transfer/update',
    'https://app.zhuanzhuan.com/zzx/transfer/update',
    'https://app.zhuanzhuan.com/zz/transfer/getzzupdateconf',
    'https://app.zhuanzhuan.com/zzx/transfer/getPatch?osVersion=35&channel=market_914&robust=1&sk=ee73132187e9b2093cfbf76b64b2e3fa&patchVer=-1',
]
for u in urls:
    try:
        req = urllib.request.Request(u, headers={
            'User-Agent': UA, 'Cookie': cookies,
            'X-Requested-With': 'com.wuba.zhuanzhuan',
        })
        r = urllib.request.urlopen(req, timeout=45, context=ctx)
        data = r.read(2_000_000)
        print('=====', u)
        print('  status', r.status, 'len', len(data), 'ctype', r.headers.get('Content-Type'))
        txt = data.decode('utf-8', 'ignore')
        print('  body:', txt[:1500])
        print()
    except Exception as e:
        print('=====', u)
        print('  ERR:', str(e)[:160])
        print()