#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""转转高价值接口实测: getmhostlist / 搜索 / 商品流, 提取返回内容与参数需求"""
import json, time, ssl, http.client, sys

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

def post(path, body, headers=None):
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
    hdrs = dict(r.getheaders())
    c.close()
    return r.status, raw, hdrs

def show(tag, path, body, headers=None):
    st, raw, hdrs = post(path, body, headers)
    txt = raw.decode('utf-8', 'replace')
    print("=== %s | %s | HTTP %s | %d B" % (tag, path, st, len(raw)))
    try:
        j = json.loads(txt)
        print("  respCode:", j.get('respCode'), "| errMsg:", (j.get('errMsg') or j.get('errorMsg') or '')[:60])
        d = j.get('respData')
        if isinstance(d, dict):
            for k, v in list(d.items())[:6]:
                s = json.dumps(v, ensure_ascii=False)
                print("   [%s] %s" % (k, s[:150]))
        elif isinstance(d, list):
            print("   respData list len:", len(d), json.dumps(d[0] if d else [], ensure_ascii=False)[:200])
        else:
            print("   respData:", str(d)[:150])
    except Exception:
        print("  RAW:", txt[:300])
    print()

# 1. 主机列表(之前44KB)
show('mhostlist', '/zz/transfer/getmhostlist', '')

# 2. 搜索接口 - 常见参数组合
for body in ['keyword=iphone', 'kw=iphone', 'q=iphone&page=1', 'keyword=iphone&page=1&pageSize=20',
             'searchKey=iphone&page=1', 'cateId=&keyword=iphone', 'keyword=iphone&sortType=0&page=1']:
    show('search', '/zz/transfer/search', body)

# 3. searchSuggest
for body in ['keyword=ip', 'kw=ip&cityId=1', 'q=ip', 'key=ip']:
    show('suggest', '/zz/transfer/searchSuggest', body)

# 4. 商品流
show('goods', '/zz/v2/zzinfoshow/getchoicegoodsinfos', '')
