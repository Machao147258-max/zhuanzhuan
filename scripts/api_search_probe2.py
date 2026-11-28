#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修正参数重测 getAllWords + searchSuggest 变体"""
import json, time, ssl, http.client, urllib.parse

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

def req(method, path, body=None, headers=None):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA, 'Connection': 'close'}
    if headers:
        h.update(headers)
    c = http.client.HTTPSConnection(HOST, 443, timeout=12, context=ctx)
    c.request(method, path, body=body, headers=h)
    r = c.getresponse()
    raw = r.read()
    hdrs = dict(r.getheaders())
    c.close()
    return r.status, raw, hdrs

def show(tag, st, raw, hdrs=None):
    txt = raw.decode('utf-8', 'replace')
    print("=== %s | HTTP %s | %d B" % (tag, st, len(raw)))
    if hdrs:
        for k in ('Set-Cookie', 'X-Zz-*', 'Content-Type'):
            if k in hdrs:
                print("  HDR %s: %s" % (k, hdrs[k][:200]))
    try:
        j = json.loads(txt)
        print("  respCode:", j.get('respCode'), "| msg:", (j.get('errMsg') or j.get('msg') or j.get('errorMsg') or '')[:100])
        d = j.get('respData')
        if isinstance(d, dict):
            for k, v in list(d.items())[:6]:
                print("   [%s] %s" % (k, json.dumps(v, ensure_ascii=False)[:160]))
        elif isinstance(d, list):
            print("   list len:", len(d), json.dumps(d[0] if d else None, ensure_ascii=False)[:200])
        else:
            print("  respData:", json.dumps(d, ensure_ascii=False)[:200])
    except Exception:
        print("  RAW:", txt[:300])
    print()

# 1. getAllWords - 正确 JSON body (guessSearchType:int, defaultWords:List)
variants = [
    {"keyword": "iphone", "sessionData": "", "from": "search", "guessSearchType": 1, "defaultWords": []},
    {"keyword": "iphone", "sessionData": "", "from": "search", "guessSearchType": 0, "defaultWords": []},
    {"keyword": "苹果", "sessionData": "", "from": "search"},
    {"keyword": "iphone", "sessionData": ""},
]
for i, v in enumerate(variants):
    st, raw, hdrs = req('POST', '/api/zzwords/getAllWords', json.dumps(v, ensure_ascii=False).encode('utf-8'),
                        {'Content-Type': 'application/json; charset=UTF-8'})
    show("getAllWords v%d %s" % (i, json.dumps(v, ensure_ascii=False)[:60]), st, raw)

# 2. searchSuggest - inputText 不带 sessionData 字段
for body in ['inputText=ip', 'inputText=ip&sessionData=', 'inputText=苹&sessionData=', 'keyword=ip&sessionData=']:
    st, raw, hdrs = req('POST', '/zz/transfer/searchSuggest', body,
                        {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'})
    show("suggest %s" % body, st, raw)

# 3. getguesssearch 变体
for body in ['keyword=iphone', 'keyword=iphone&sessionData=', 'keyword=苹果&from=search&sessionData=']:
    st, raw, hdrs = req('POST', '/zz/v2/zzlogic/getguesssearch', body,
                        {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'})
    show("guess %s" % body, st, raw)

# 4. 主 /zz/transfer/search - 无 Cookie + 带假 Cookie
for ck in [None, 'zz_cookie_test=1']:
    h = {}
    if ck:
        h['Cookie'] = ck
    st, raw, hdrs = req('POST', '/zz/transfer/search', 'keyword=iphone&page=1',
                        {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8', **h})
    show("search ck=%r" % (ck,), st, raw)