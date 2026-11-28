#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主搜索完整参数还原实测 + searchSuggest 加 sessionStr 变体"""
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
        return json.dumps({"sessionId": sid}, separators=(',', ':'))
    return json.dumps({"sessionId": sid, "init_from": init_from}, separators=(',', ':'))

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
    if hdrs:
        for k in ('Set-Cookie',):
            if k in hdrs: print("  Set-Cookie:", hdrs[k][:200])
    try:
        j = json.loads(txt)
        print("  respCode:", j.get('respCode'), "| msg:", (j.get('errMsg') or j.get('msg') or '')[:90])
        d = j.get('respData')
        if isinstance(d, dict):
            for k, v in list(d.items())[:8]:
                print("   [%s] %s" % (k, json.dumps(v, ensure_ascii=False)[:140]))
        elif isinstance(d, list):
            print("   list len:", len(d))
        else:
            print("  respData:", json.dumps(d, ensure_ascii=False)[:160])
    except Exception:
        print("  RAW:", txt[:400])
    print()

CT = {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'}
sess = make_session_data("search")
ts = str(int(time.time() * 1000))

def build_search_body(kw, pagenum=1):
    return up.urlencode({
        'keyword': kw, 'pagenum': pagenum, 'pagesize': '20',
        'searchfrom': 'search', 'init_from': 'search', 'searchPageSource': 'search',
        'pushcode': 'search', 'fm': '', 'usePgParam': '1', 'requestmark': ts,
        'sessionStr': sess, 'search_9_0_0': 'B', 'searchAccurateFilterAB': '2',
        'recModelAB': '1', 'changeIntention': '0', 'searcfilterhmove2zzsearch': '1',
        'searchStandardPropertiesAB': '', 'keywordExtParam': '', 'eventTrackExtMap': '',
        'feedWord': '', 'tabId': '', 'areaId': '', 'sortpolicy': '',
        'extendParams': '', 'pageIdParams': '', 'transparentParam': '',
        'businessExtParam': '', 'filtrateType': '', 'pgSuggestCate': '',
        'jumpUrlCateFilterParams': '', 'searchExtendParams': '',
    })

tests = [
    ('main-full-iphone', 'POST', '/zz/transfer/search', build_search_body('iphone')),
    ('main-full-apple', 'POST', '/zz/transfer/search', build_search_body('苹果')),
    ('main-full-mac', 'POST', '/zz/transfer/search', build_search_body('MacBook')),
    ('suggest-sess', 'POST', '/zz/transfer/searchSuggest', up.urlencode({'inputText': 'ip', 'sessionData': sess})),
    ('suggest-str', 'POST', '/zz/transfer/searchSuggest', up.urlencode({'inputText': 'ip', 'sessionStr': sess})),
]
for tag, m, p, b in tests:
    try:
        st, raw, hdrs = req(m, p, b, CT)
        show(tag, st, raw, hdrs)
    except Exception as e:
        print("=== %s | ERROR %s" % (tag, e)); print()