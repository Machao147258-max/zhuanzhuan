# -*- coding: utf-8 -*-
"""SearchRequest 34 方法全补 + 基类自动附加参数挖掘"""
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
full = {
    # 34 方法全覆盖
    'keyword': 'iphone', 'eventTrackExtMap': '{}', 'feedWord': '',
    'pagesize': '20', 'searcfilterhmove2zzsearch': '1', 'searchfrom': '1',
    'init_from': '', 'searchPageSource': '1', 'pushcode': '0', 'fm': '0',
    'usePgParam': '1', 'requestmark': '1', 'sessionStr': '20',
    'search_9_0_0': 'B', 'searchAccurateFilterAB': '2', 'keywordExtParam': '',
    'searchFullLifecycleParam': '', 'extendParams': sd(),
    'searchStandardPropertiesAB': '', 'recModelAB': '1', 'changeIntention': '0',
    'b2cInfoCardAB': '', 'pagenum': '1', 'tabId': '0', 'transparentParam': '',
    'pageIdParams': '{}', 'areaid': '', 'activitytype': '0', 'filtrateType': '',
    'filterModuleServerParamsInput': '', 'businessExtParam': '',
    'jumpUrlCateFilterParams': '', 'sortPolicy': '0', 'pgSuggestCate': '',
    # 公共参数猜测
    'deviceId': 'testdeviceid0123456789', 'zzht': 'a_15',
    'versionName': '12.13.0', 'appVersion': '12.13.0',
}
body = urllib.parse.urlencode(full)
st, raw = post(P, body)
print('全量34+公共: HTTP %d %r' % (st, raw[:400]))
time.sleep(1)

# 逐个删公共参数找破坏者
for k in ['deviceId', 'zzht', 'versionName', 'appVersion', 'sortPolicy', 'pgSuggestCate',
          'transparentParam', 'tabId', 'pageIdParams', 'eventTrackExtMap']:
    p2 = dict(full)
    del p2[k]
    st2, raw2 = post(P, urllib.parse.urlencode(p2))
    if 'respCode\":0' in raw2 or 'infoData' in raw2:
        print(' 删 %-22s -> ★ 成功: %s' % (k, raw2[:150]))
        break
    time.sleep(0.4)
else:
    print('仍缺必填。')