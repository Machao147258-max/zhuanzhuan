#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主搜索完整参数 + searchSuggest 带更多 header 变体"""
import json, time, ssl, http.client, random, string, datetime, urllib.parse as up

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

def gen_session_id():
    d = datetime.datetime.now().strftime('%y%m%d')
    rnd = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(4))
    return "V1008" + d + rnd

def make_session_data(init_from=None):
    sid = gen_session_id()
    if init_from is None:
        return json.dumps({"sessionId": sid})
    return json.dumps({"sessionId": sid, "init_from": init_from})

def req(method, path, body=None, headers=None, cookie=None):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA, 'Connection': 'close'}
    if cookie: h['Cookie'] = cookie
    if headers: h.update(headers)
    c = http.client.HTTPSConnection(HOST, 443, timeout=15, context=ctx)
    c.request(method, path, body=body, headers=h)
    r = c.getresponse()
    raw = r.read()
    hdrs = dict(r.getheaders())
    c.close()
    return r.status, raw, hdrs

def show(tag, st, raw, hdrs=None):
    txt = raw.decode('utf-8', 'replace')
    print("=== %s | HTTP %s | %d B" % (tag, st, len(raw)))
    if hdrs and 'Set-Cookie' in hdrs:
        print("  Set-Cookie:", hdrs['Set-Cookie'][:150])
    try:
        j = json.loads(txt)
        print("  respCode:", j.get('respCode'), "| msg:", (j.get('errMsg') or j.get('msg') or '')[:80])
        d = j.get('respData')
        if isinstance(d, dict):
            for k, v in list(d.items())[:6]:
                print("   [%s] %s" % (k, json.dumps(v, ensure_ascii=False)[:150]))
        elif isinstance(d, list):
            print("   list len:", len(d), json.dumps(d[0] if d else None, ensure_ascii=False)[:200])
        else:
            print("  respData:", json.dumps(d, ensure_ascii=False)[:160])
    except Exception:
        print("  RAW:", txt[:300])
    print()

CT = {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'}
sd = make_session_data("search")

# 1. 主搜索 - SearchRequest 全字段关键项
search_params = [
    ('main-v1', 'keyword=iphone&pagenum=1&pagesize=20&from=search&sessionStr=' + up.quote(sd)),
    ('main-v2', 'keyword=' + up.quote('苹果') + '&pagenum=1&pagesize=20&sessionStr=' + up.quote(sd) + '&searchfrom=search&sortpolicy=by-default'),
    ('main-v3', 'keyword=iphone&pagenum=1&pagesize=20&sessionStr=' + up.quote(make_session_data()) ),
    ('main-v4', 'keyword=iphone&pagenum=1&pagesize=20&sessionData=' + up.quote(sd)),
]
for tag, b in search_params:
    st, raw, hdrs = req('POST', '/zz/transfer/search', b, CT)
    show(tag, st, raw, hdrs)

# 2. searchSuggest - inputText 转义 + Cookie
for tag, b, ck in [
    ('sug1', 'inputText=' + up.quote('iphone') + '&sessionData=' + up.quote(sd), None),
    ('sug2', 'inputText=' + up.quote('苹果') + '&sessionData=' + up.quote(sd), 'zzc=1; __zzcookie=abc; zz_mx=1'),
    ('sug3-get', None, None),  # GET 方式
]:
    if tag == 'sug3-get':
        st, raw, hdrs = req('GET', '/zz/transfer/searchSuggest?inputText=' + up.quote('iphone') + '&sessionData=' + up.quote(sd))
    else:
        st, raw, hdrs = req('POST', '/zz/transfer/searchSuggest', b, CT, cookie=ck)
    show(tag, st, raw, hdrs)