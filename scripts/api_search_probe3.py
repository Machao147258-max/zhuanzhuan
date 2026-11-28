#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单独测试 getguesssearch / 主 search / searchSuggest 更多变体（含异常捕获）"""
import json, time, ssl, http.client, urllib.parse, traceback

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

def req(method, path, body=None, headers=None, timeout=15):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA, 'Connection': 'close'}
    if headers:
        h.update(headers)
    c = http.client.HTTPSConnection(HOST, 443, timeout=timeout, context=ctx)
    c.request(method, path, body=body, headers=h)
    r = c.getresponse()
    raw = r.read()
    c.close()
    return r.status, raw

def show(tag, st, raw):
    txt = raw.decode('utf-8', 'replace')
    print("=== %s | HTTP %s | %d B" % (tag, st, len(raw)))
    try:
        j = json.loads(txt)
        print("  respCode:", j.get('respCode'), "| msg:", (j.get('errMsg') or j.get('msg') or '')[:80])
        d = j.get('respData')
        if isinstance(d, dict):
            for k, v in list(d.items())[:5]:
                print("   [%s] %s" % (k, json.dumps(v, ensure_ascii=False)[:150]))
        elif isinstance(d, list):
            print("   list len:", len(d))
        else:
            print("  respData:", json.dumps(d, ensure_ascii=False)[:160])
    except Exception:
        print("  RAW:", txt[:300])
    print()

tests = [
    ('guess1', 'POST', '/zz/v2/zzlogic/getguesssearch', 'keyword=iphone'),
    ('guess2', 'POST', '/zz/v2/zzlogic/getguesssearch', 'keyword=iphone&from=search&channel=101&sessionData='),
    ('guess3', 'POST', '/zz/v2/zzlogic/getguesssearch', 'keyword=xiaomi&from=search'),
    ('search1', 'POST', '/zz/transfer/search', 'keyword=iphone&page=1&pageSize=20'),
    ('search2', 'POST', '/zz/transfer/search', 'keyword=iphone&page=1&source=101'),
    ('search3', 'GET', '/zz/transfer/search?keyword=iphone&page=1', None),
    ('suggest-gate', 'GET', '/zz/transfer/searchSuggest?inputText=ip', None),
    ('wordsjump', 'GET', '/zz/v2/zzlogic/getwordsjumpinfo?keyword=iphone', None),
    ('searchpubparam', 'POST', '/zz/v2/zzpost/searchpubparamwithgroup', 'keyword=iphone&type=1&from=search'),
    ('hotrank', 'GET', '/zz/v2/zzlogic/gethotwordsrankinglist', None),
]
for tag, m, p, b in tests:
    try:
        st, raw = req(m, p, b)
        show(tag, st, raw)
    except Exception as e:
        print("=== %s | ERROR: %s" % (tag, e))
        print()