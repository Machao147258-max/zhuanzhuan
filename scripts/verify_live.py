# -*- coding: utf-8 -*-
"""转转签名联调验证：离线复现签名 -> 构造 SignInterceptor 请求 -> 打只读接口
链路（REPORT 2.1b）:
  map = {业务参数..., zzReqT: 毫秒}
  zzReqAllParam = "k1|k2|..." (key 列表, | 分隔)
  sortParams     = URLEncode(sorted k=v 拼接)
  sign           = zz_sign(sortParams, deviceId=任意32hex)
  headers        = {zzReqAllParam, zzReqSign, zzReqT, zzht:a_15}
"""
import os, sys, time, re, json, ssl, http.client, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sign_py import zz_sign


def java_urlencode(s):
    """近似 Java URLEncoder.encode：空格->+，/ 不编码，-_.* 不编码"""
    return urllib.parse.quote_plus(s, safe='-_.*')


def build(device_id, params: dict):
    """params 已含 zzReqT。返回 (url_body_map, headers)"""
    # zzReqAllParam: key 列表 | 分隔
    keys = list(params.keys())
    zzAll = "|".join(keys)
    # sortParams: sorted k=v 无分隔拼接 -> URLEncode
    sp = "".join("%s=%s" % (k, params[k]) for k in sorted(params.keys()))
    sp_enc = java_urlencode(sp)
    sign = zz_sign(sp_enc, device_id)
    return {
        'zzReqAllParam': zzAll,
        'zzReqSign': sign,
        'zzReqT': params['zzReqT'],
        'zzht': 'a_15',
        'sortParams': sp_enc,
    }


def call(path, params, device_id):
    req = build(device_id, params)
    headers = {
        'zzReqAllParam': req['zzReqAllParam'],
        'zzReqSign': req['zzReqSign'],
        'zzReqT': req['zzReqT'],
        'zzht': req['zzht'],
        'User-Agent': 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Connection': 'close',
    }
    t0 = time.time()
    try:
        c = http.client.HTTPSConnection('app.zhuanzhuan.com', 443, timeout=15,
                                        context=ssl._create_unverified_context())
        c.request('POST', path, body='', headers=headers)
        r = c.getresponse()
        raw = r.read()
        hdrs = dict(r.getheaders())
        c.close()
        ms = int((time.time() - t0) * 1000)
        return r.status, raw, hdrs, ms, headers
    except Exception as e:
        return -1, str(e).encode(), {}, 0, headers


if __name__ == '__main__':
    device_id = "0123456789abcdef0123456789abcdef"   # 自造 32 hex
    now = str(int(time.time() * 1000))

    print('=' * 76)
    print('用例 1: getOpenScreen（开屏，无业务参数）')
    print('=' * 76)
    st, raw, hdrs, ms, h = call('/zz/v2/zzlogic/getOpenScreen', {'zzReqT': now}, device_id)
    print('  sign     :', h['zzReqSign'])
    print('  allParam :', h['zzReqAllParam'])
    print('  HTTP %d  %dms  body=%dB' % (st, ms, len(raw)))
    print('  Server   :', hdrs.get('Server'))
    print('  响应前 300:')
    print('  ', raw.decode('utf-8', 'replace')[:300].replace('\n', ' '))

    print()
    print('=' * 76)
    print('用例 2: searchSuggest（搜索建议，带参数）')
    print('=' * 76)
    p2 = {'keyword': 'iphone', 'zzReqT': now}
    st, raw, hdrs, ms, h = call('/zz/transfer/searchSuggest', p2, device_id)
    print('  sign     :', h['zzReqSign'])
    print('  allParam :', h['zzReqAllParam'])
    print('  HTTP %d  %dms  body=%dB' % (st, ms, len(raw)))
    print('  响应前 300:')
    print('  ', raw.decode('utf-8', 'replace')[:300].replace('\n', ' '))
