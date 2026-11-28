#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""有状态会话：先 GET 建立 Cookie（id58），再带 Cookie 请求主搜索"""
import json, time, ssl, http.client, random, string, datetime, urllib.parse as up

HOST = 'app.zhuanzhuan.com'
ctx = ssl._create_unverified_context()
UA = 'Dalvik/2.1.0 (Linux; U; Android 13; zhuanzhuan 12.13.0)'

class Sess:
    def __init__(self):
        self.cookies = {}
    def update_cookies(self, hdrs):
        for k, v in hdrs.items():
            if k.lower() == 'set-cookie':
                # 可能有多个，逗号分隔会截断，这里取第一个分号前的完整段
                part = v.split(';')[0]
                if '=' in part:
                    self.cookies[part.split('=')[0]] = part.split('=', 1)[1]
    def cookie_header(self):
        return '; '.join('%s=%s' % (k, v) for k, v in self.cookies.items())
    def req(self, method, path, body=None, headers=None, use_cookie=True):
        h = {'zzReqT': str(int(time.time() * 1000)), 'User-Agent': UA, 'Connection': 'close'}
        if use_cookie and self.cookies:
            h['Cookie'] = self.cookie_header()
        if headers: h.update(headers)
        c = http.client.HTTPSConnection(HOST, 443, timeout=15, context=ctx)
        c.request(method, path, body=body, headers=h)
        r = c.getresponse()
        raw = r.read()
        hdrs = dict(r.getheaders())
        self.update_cookies(hdrs)
        c.close()
        return r.status, raw, hdrs

def gen_session_id():
    d = datetime.datetime.now().strftime('%y%m%d')
    rnd = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(4))
    return "V1008" + d + rnd

def make_session_data(init_from=None):
    sid = gen_session_id()
    if init_from is None:
        return json.dumps({"sessionId": sid}, separators=(',', ':'))
    return json.dumps({"sessionId": sid, "init_from": init_from}, separators=(',', ':'))

def show(tag, st, raw, hdrs=None):
    txt = raw.decode('utf-8', 'replace')
    print("=== %s | HTTP %s | %d B" % (tag, st, len(raw)))
    if hdrs and 'Set-Cookie' in hdrs:
        print("  SC:", hdrs['Set-Cookie'][:120])
    try:
        j = json.loads(txt)
        print("  respCode:", j.get('respCode'), "| msg:", repr((j.get('errMsg') or j.get('msg') or ''))[:80])
        d = j.get('respData')
        if isinstance(d, dict):
            ks = list(d.keys())[:6]
            for k in ks:
                print("   [%s] %s" % (k, json.dumps(d[k], ensure_ascii=False)[:130]))
        elif isinstance(d, list):
            print("   list len:", len(d), json.dumps(d[0] if d else None, ensure_ascii=False)[:150])
        else:
            print("  respData:", json.dumps(d, ensure_ascii=False)[:150])
    except Exception:
        print("  RAW:", txt[:200])
    print()

s = Sess()
CT = {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'}

# 1. 建立会话：先 GET 首页/热词榜拿 Cookie
st, raw, hdrs = s.req('GET', '/zz/v2/zzlogic/gethotwordsrankinglist')
print("warmup 热词榜:", st, len(raw), "cookies:", s.cookies)
print()

sess = make_session_data("search")
ts = str(int(time.time() * 1000))
params = {
    'keyword': 'iphone', 'pagenum': '1', 'pagesize': '20',
    'searchfrom': 'search', 'init_from': 'search', 'searchPageSource': 'search',
    'pushcode': 'search', 'fm': '', 'usePgParam': '1', 'requestmark': ts,
    'sessionStr': sess, 'search_9_0_0': 'B', 'searchAccurateFilterAB': '2',
    'recModelAB': '1', 'changeIntention': '0', 'searcfilterhmove2zzsearch': '1',
    'keywordExtParam': '', 'eventTrackExtMap': '', 'feedWord': '', 'tabId': '',
    'areaId': '', 'sortpolicy': '', 'extendParams': '', 'pageIdParams': '',
    'transparentParam': '', 'businessExtParam': '', 'filtrateType': '',
    'pgSuggestCate': '', 'jumpUrlCateFilterParams': '', 'searchExtendParams': '',
    'searchStandardPropertiesAB': '',
}
body = up.urlencode(params)

# 2. 带 Cookie 请求主搜索
st, raw, hdrs = s.req('POST', '/zz/transfer/search', body, CT)
show('main-post-cookie', st, raw, hdrs)

# 3. GET 方式（参数放 URL）
st, raw, hdrs = s.req('GET', '/zz/transfer/search?' + body)
show('main-get-cookie', st, raw, hdrs)

# 4. 热词榜细节
st, raw, hdrs = s.req('GET', '/zz/v2/zzlogic/gethotwordsrankinglist')
show('hotrank-detail', st, raw, hdrs)