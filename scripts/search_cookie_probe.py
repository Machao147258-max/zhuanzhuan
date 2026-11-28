# -*- coding: utf-8 -*-
"""黑盒: search 缺的参数是否在 cookie / header"""
import json, time, ssl, http.client, random, string, datetime, urllib.parse, hashlib

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'
DEV = 'testdeviceid0123456789'


def post(path, body, hdrs=None):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA,
         'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
         'Connection': 'close'}
    if hdrs:
        h.update(hdrs)
    try:
        c = http.client.HTTPSConnection(HOST, 443, timeout=10, context=ctx)
        c.request('POST', path, body=body, headers=h)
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
full = {
    'keyword': 'iphone', 'eventTrackExtMap': '{}', 'feedWord': '',
    'pagesize': '20', 'searcfilterhmove2zzsearch': '1', 'searchfrom': '1',
    'init_from': '', 'searchPageSource': '1', 'pushcode': '0', 'fm': '0',
    'usePgParam': '1', 'requestmark': '1', 'sessionStr': '20',
    'search_9_0_0': 'B', 'searchAccurateFilterAB': '2',
    'extendParams': sd(), 'recModelAB': '1', 'changeIntention': '0',
    'pagenum': '1', 'tabId': '0', 'pageIdParams': '{}',
}
body = urllib.parse.urlencode(full)

# 各种 header/cookie 组合
tests = [
    ('基线无头', None),
    ('srv_假cookie', {'Cookie': 'srv_token=abc123'}),
    ('多个srv_cookie', {'Cookie': 'srv_58token=abc; srv_uid=123; srv_sid=xyz'}),
    ('Referer', {'Referer': 'https://app.zhuanzhuan.com/'}),
    ('zzht', {'zzht': 'a_15'}),
    ('deviceId-header', {'deviceId': DEV}),
    ('X-Forwarded', {'X-Forwarded-For': '1.2.3.4'}),
]
for name, hx in tests:
    st, raw = post(P, body, hx)
    changed = 'respCode\":0' in raw or 'infoData' in raw or 'itemList' in raw
    print('%-22s HTTP %d %r %s' % (name, st, raw[:110], ' ★★★ 命中!' if changed else ''))
    time.sleep(0.8)