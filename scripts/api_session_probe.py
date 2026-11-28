#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用还原的 sessionData 格式实测 searchSuggest / getguesssearch / 主 search"""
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

def req(method, path, body=None, headers=None):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA, 'Connection': 'close'}
    if headers: h.update(headers)
    c = http.client.HTTPSConnection(HOST, 443, timeout=15, context=ctx)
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
                print("   [%s] %s" % (k, json.dumps(v, ensure_ascii=False)[:160]))
        elif isinstance(d, list):
            print("   list len:", len(d), json.dumps(d[0] if d else None, ensure_ascii=False)[:200])
        else:
            print("  respData:", json.dumps(d, ensure_ascii=False)[:160])
    except Exception:
        print("  RAW:", txt[:300])
    print()

sd = make_session_data()
print("sessionId sample:", gen_session_id())
print("sessionData sample:", sd)
print("sessionData+from:", make_session_data("search"))
print()

tests = [
    ('suggest-json', 'POST', '/zz/transfer/searchSuggest',
     'inputText=ip&sessionData=' + up.quote(sd)),
    ('suggest-from', 'POST', '/zz/transfer/searchSuggest',
     'inputText=' + up.quote('苹果') + '&sessionData=' + up.quote(make_session_data("search"))),
    ('guess-json', 'POST', '/zz/v2/zzlogic/getguesssearch',
     'keyword=iphone&sessionData=' + up.quote(sd)),
    ('getsearchword-json', 'POST', '/zz/transfer/getsearchword',
     'abValue=&pageNo=1&from=search&sessionData=' + up.quote(make_session_data("search"))),
]
for tag, m, p, b in tests:
    try:
        st, raw = req(m, p, b)
        show(tag, st, raw)
    except Exception as e:
        print("=== %s | ERROR %s" % (tag, e)); print()