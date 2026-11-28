#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用逆向得到的真实参数调用 search 系列接口"""
import json, time, ssl, http.client, urllib.parse

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

def post_form(path, fields, headers=None):
    body = urllib.parse.urlencode(fields)
    h = {'zzReqT': str(int(time.time() * 1000)),
         'User-Agent': UA,
         'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
         'Connection': 'close'}
    if headers:
        h.update(headers)
    c = http.client.HTTPSConnection(HOST, 443, timeout=12, context=ctx)
    c.request('POST', path, body=body, headers=h)
    r = c.getresponse()
    raw = r.read()
    c.close()
    return r.status, raw

def get(path, headers=None):
    h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA, 'Connection': 'close'}
    if headers:
        h.update(headers)
    c = http.client.HTTPSConnection(HOST, 443, timeout=12, context=ctx)
    c.request('GET', path, headers=h)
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
            for k, v in list(d.items())[:8]:
                print("   [%s] %s" % (k, json.dumps(v, ensure_ascii=False)[:180]))
        else:
            print("  respData:", json.dumps(d, ensure_ascii=False)[:220])
    except Exception:
        print("  RAW:", txt[:280])
    print()

SD = ""  # sessionData 先用空值/变体测试

# 1. searchSuggest - 真实参数 inputText
for sd, it in [("", "ip"), ("", "iphone"), (SD, "苹果")]:
    st, raw = post_form('/zz/transfer/searchSuggest', {'inputText': it, 'sessionData': sd})
    show("suggest inputText=%s sd=%r" % (it, sd), st, raw)

# 2. getguesssearch
st, raw = post_form('/zz/v2/zzlogic/getguesssearch', {'keyword': 'iphone', 'sessionData': SD})
show("getguesssearch", st, raw)

# 3. getsearchword
st, raw = post_form('/zz/transfer/getsearchword', {'abValue': '', 'pageNo': '1', 'from': '', 'sessionData': SD})
show("getsearchword", st, raw)

# 4. getwordsjumpinfo
st, raw = get('/zz/v2/zzlogic/getwordsjumpinfo?keyword=iphone')
show("getwordsjumpinfo", st, raw)

# 5. searchpubparamwithgroup
st, raw = post_form('/zz/v2/zzpost/searchpubparamwithgroup', {'keyword': 'iphone', 'type': '', 'from': ''})
show("searchpubparamwithgroup", st, raw)

# 6. getSearchRecord
st, raw = get('/zz/transfer/getsearchrecordv2?search1114AB=0')
show("getsearchrecordv2", st, raw)

# 7. clearSearchRecord
st, raw = post_form('/zz/transfer/clearSearchRecord', {})
show("clearSearchRecord", st, raw)

# 8. getShowCaseWords
st, raw = post_form('/api/zzlogic/getShowCaseWords', {})
show("getShowCaseWords", st, raw)

# 9. getAllWords (JSON body)
body = json.dumps({"keyword": "iphone", "from": "search", "guessSearchType": "1", "sessionData": SD, "defaultWords": ""})
h = {'Content-Type': 'application/json; charset=UTF-8'}
c = http.client.HTTPSConnection(HOST, 443, timeout=12, context=ctx)
c.request('POST', '/api/zzwords/getAllWords', body=body, headers={
    'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA, 'Content-Type': 'application/json; charset=UTF-8', 'Connection': 'close'})
r = c.getresponse()
raw = r.read()
c.close()
show("getAllWords(json)", r.status, raw)

# 10. sellingData
st, raw = post_form('/zz/v2/zzlogic/getsellidleconfig', {})
show("getsellidleconfig", st, raw)