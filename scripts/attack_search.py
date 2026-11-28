# -*- coding: utf-8 -*-
"""SearchRequest 全参数攻 search（pagenum/pagesize/searchfrom/extendParams...）"""
import json, time, ssl, http.client, random, string, datetime, urllib.parse

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'


def post(path, body):
    try:
        c = http.client.HTTPSConnection(HOST, 443, timeout=10, context=ctx)
        c.request('POST', path, body=body, headers={
            'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA,
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Connection': 'close'})
        r = c.getresponse()
        raw = r.read()
        c.close()
        return r.status, raw.decode('utf-8', 'replace')
    except Exception as e:
        return -1, str(e)[:80]


def sd():
    sid = 'V1008' + datetime.datetime.now().strftime('%y%m%d') + \
          ''.join(random.choices(string.ascii_letters + string.digits, k=4))
    return json.dumps({'sessionId': sid, 'init_from': ''}, ensure_ascii=False)


P = '/zz/transfer/search'
EP = sd()  # extendParams = sessionData json
tests = [
    ('pagenum/pagesize', {'keyword': 'iphone', 'pagenum': '1', 'pagesize': '20'}),
    ('+searchfrom', {'keyword': 'iphone', 'pagenum': '1', 'pagesize': '20', 'searchfrom': '1'}),
    ('+extendParams', {'keyword': 'iphone', 'pagenum': '1', 'pagesize': '20', 'extendParams': EP}),
    ('+searchfrom+extendParams', {'keyword': 'iphone', 'pagenum': '1', 'pagesize': '20',
                                  'extendParams': EP, 'searchfrom': '1', 'init_from': ''}),
    ('全量尝试', {'keyword': 'iphone', 'pagenum': '1', 'pagesize': '20', 'extendParams': EP,
                'searchfrom': '1', 'init_from': '', 'fm': '0', 'activitytype': '0',
                'requestmark': '1', 'searchPageSource': '1', 'pushcode': '0'}),
]
for name, params in tests:
    body = urllib.parse.urlencode(params)
    st, raw = post(P, body)
    hit = 'respCode\":0' in raw or 'infoData' in raw or 'itemList' in raw or 'goodsList' in raw
    tag = ' ★★★ 命中数据!' if hit else ('+DIFF' if '缺少参数' not in raw else '')
    print('%-28s HTTP %d %r %s' % (name, st, raw[:150], tag))
    time.sleep(1)