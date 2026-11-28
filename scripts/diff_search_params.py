# -*- coding: utf-8 -*-
"""差分: 找出 /zz/transfer/search 的必填参数"""
import json, time, ssl, http.client, random, string, datetime, urllib.parse

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'


def post(path, body, extra_hdrs=None):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA,
         'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
         'Connection': 'close'}
    if extra_hdrs:
        h.update(extra_hdrs)
    try:
        c = http.client.HTTPSConnection(HOST, 443, timeout=10, context=ctx)
        c.request('POST', path, body=body, headers=h)
        r = c.getresponse()
        raw = r.read()
        c.close()
        return r.status, raw.decode('utf-8', 'replace')[:220]
    except Exception as e:
        return -1, str(e)[:60]


def sd():
    sid = 'V1008' + datetime.datetime.now().strftime('%y%m%d') + \
          ''.join(random.choices(string.ascii_letters + string.digits, k=4))
    return urllib.parse.quote(json.dumps({'sessionId': sid, 'init_from': ''}, ensure_ascii=False))


P = '/zz/transfer/search'
s = sd()
base = {'keyword': 'iphone', 'page': '1'}
print('基线: keyword=iphone page=1   ->', post(P, urllib.parse.urlencode(base))[1])
print()
# 候选必填参数逐个叠加
cands = ['sessionData', 'pageSize', 'from', 'appType', 'channel', 'needRecommend', 'searchType',
         'searchChannel', 'flip', 'q', 'oldKeyword', 'nobubble', 'deviceId', 'zzht', 'source', 'isJd',
         'sortType', 'priceFilter', 'cateId', 'filter', 'firstPage', 'adSource', 'mark', 'mapType']
for k in cands:
    b = dict(base)
    v = s if k == 'sessionData' else ('1' if k in ('pageSize', 'from', 'appType', 'searchType', 'sortType') else '0' if k in ('needRecommend', 'isJd', 'nobubble') else ('testdeviceid0123456789' if k == 'deviceId' else 'zz' if k == 'zzht' else 'x'))
    b[k] = v
    st, raw = post(P, urllib.parse.urlencode(b))
    tag = '***CHANGED***' if ('respCode":0' in raw or 'infoData' in raw or 'items' in raw or 'goodsList' in raw) else ('+DIFF' if '缺少参数' not in raw and '参数' not in raw[:60] else '')
    print('  +%-14s -> HTTP %d %r %s' % (k, st, raw[:90], tag))
    time.sleep(0.5)