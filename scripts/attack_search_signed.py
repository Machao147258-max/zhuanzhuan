# -*- coding: utf-8 -*-
"""带完整签名头打 search —— 验证 search 是否签名强制接口
签名算法(已锁定): sortParams=字典序 key=value 拼接 -> URLEncoder
  X[i] = sort[(2i)%lenIn] ^ dev[(2i+1)%lenDev]
  sign = MD5(X || 'smiletozz')
"""
import json, time, ssl, http.client, random, string, datetime, urllib.parse, hashlib

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'
DEV = 'testdeviceid0123456789'


def make_sign(params: dict, device_id: str) -> str:
    """离线复现 libsignLib.getSign(JNI)"""
    keys = sorted(params.keys())
    sp = ''.join('%s=%s' % (k, params[k]) for k in keys)
    sp = urllib.parse.quote(sp, safe='')
    spb = sp.encode()
    db = device_id.encode()
    n = max(len(spb), len(db))
    x = bytearray(n)
    for i in range(n):
        a = spb[(2 * i) % len(spb)] if spb else 0
        b = db[(2 * i + 1) % len(db)] if db else 0
        x[i] = a ^ b
    return hashlib.md5(bytes(x) + b'smiletozz').hexdigest()


def post(path, body, hdrs_extra=None):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA,
         'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
         'Connection': 'close'}
    if hdrs_extra:
        h.update(hdrs_extra)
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

# 用例: 全参数 + 签名
cases = [
    ('裸 keyword', {'keyword': 'iphone', 'pagenum': '1', 'pagesize': '20'}),
    ('全34参数', {'keyword': 'iphone', 'eventTrackExtMap': '{}', 'feedWord': '',
                'pagesize': '20', 'searcfilterhmove2zzsearch': '1', 'searchfrom': '1',
                'init_from': '', 'searchPageSource': '1', 'pushcode': '0', 'fm': '0',
                'usePgParam': '1', 'requestmark': '1', 'sessionStr': '20',
                'search_9_0_0': 'B', 'searchAccurateFilterAB': '2', 'keywordExtParam': '',
                'searchFullLifecycleParam': '', 'extendParams': sd(),
                'searchStandardPropertiesAB': '', 'recModelAB': '1', 'changeIntention': '0',
                'b2cInfoCardAB': '', 'pagenum': '1', 'tabId': '0',
                'pageIdParams': '{}'}),
]
for name, params in cases:
    # 无签名
    st, raw = post(P, urllib.parse.urlencode(params))
    print('%s 无签名: HTTP %d %r' % (name, st, raw[:120]))
    # 带签名
    sign = make_sign(params, DEV)
    keys_sorted = sorted(params.keys())
    allparam = '|'.join(keys_sorted)
    hdr = {'zzReqSign': sign, 'zzReqAllParam': allparam,
           'deviceId': DEV, 'zzht': 'a_15'}
    st, raw = post(P, urllib.parse.urlencode(params), hdr)
    print('%s 带签名: HTTP %d %r' % (name, st, raw[:250]))
    print()
    time.sleep(1)