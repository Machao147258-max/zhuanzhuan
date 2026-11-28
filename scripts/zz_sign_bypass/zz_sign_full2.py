# -*- coding: utf-8 -*-
"""zz_sign_full2.py — 带 gzip 解压，完整签名在线测试主 search/searchSuggest。"""
import sys, ssl, time, hashlib, http.client, urllib.parse, random, string, gzip, io, json
sys.stdout.reconfigure(encoding='utf-8')

HOST = "app.zhuanzhuan.com"
UA = "Dalvik/2.1.0 (Linux; U; Android 12; zhuanzhuan/12.13.0)"

SKIP = {"logId","reqUid","logStr","clientIp","version","appType","token",
        "UPLOADED_LOGFILE_KEY","UPLOADED_LOGFILE_NAME","lat","lon",
        "headerMap","cookieMap","realUrl"}

def is_legal(s):
    if not s or len(s) > 1024 or s in SKIP:
        return False
    return all(c.isalnum() or c == '_' for c in s)

def get_sort_params(m):
    sb = []
    for k in sorted(m.keys()):
        if k:
            sb.append(f"{k}={m.get(k) or ''}")
    return urllib.parse.quote(''.join(sb), safe='')

def native_sign(sort_params, devid):
    if not sort_params or not devid:
        return ""
    b1 = sort_params.encode('utf-8')
    b2 = devid.encode('utf-8')
    n = len(b1)
    buf = bytearray(n)
    for i in range(n):
        buf[i] = b1[(2*i) % n] ^ b2[(2*i+1) % len(b2)]
    return hashlib.md5(bytes(buf) + b"smiletozz").hexdigest()

def build_sign(headers, zztk, body_params, query_params, devid):
    m = {}
    for k, v in headers.items():
        if k.lower() == "cookie":
            continue
        if is_legal(k) and v is not None:
            m[k] = v
    m["zztk"] = zztk
    zzreqt = str(int(time.time() * 1000))
    m["zzReqT"] = zzreqt
    for k, v in body_params.items():
        if is_legal(k) and v is not None and v not in ("null", "undefined"):
            m[k] = v
    for k, v in query_params.items():
        if is_legal(k) and v is not None and v not in ("null", "undefined"):
            m[k] = v
    allparam = "|".join(m.keys())
    sp = get_sort_params(m)
    sign = native_sign(sp, devid)
    return m, allparam, sign, zzreqt

def req(method, path, body=None, headers=None, cookies=""):
    c = http.client.HTTPSConnection(HOST, 443, timeout=20,
                                    context=ssl._create_unverified_context())
    h = {"User-Agent": UA, "Accept-Encoding": "gzip"}
    if headers:
        h.update(headers)
    if cookies:
        h["Cookie"] = cookies
    c.request(method, path, body=body, headers=h)
    r = c.getresponse()
    raw = r.read()
    cd = r.getheader("Content-Encoding", "")
    if "gzip" in cd:
        try:
            raw = gzip.decompress(raw)
        except Exception:
            pass
    try:
        txt = raw.decode('utf-8', 'replace')
    except Exception:
        txt = repr(raw)
    hdrs = {k.lower(): v for k, v in r.getheaders()}
    c.close()
    return r.status, hdrs, txt

def test(path, method, body_params, query_params, devid, cookies="", label=""):
    base_headers = {"Host": HOST, "Content-Type": "application/x-www-form-urlencoded"}
    m, allparam, sign, zzreqt = build_sign(base_headers, "", body_params, query_params, devid)
    extra = {"zzReqAllParam": allparam, "zzReqSign": sign, "zzReqT": zzreqt, "zzht": "a_15"}
    qs = urllib.parse.urlencode(query_params) if query_params else ""
    url = path + ("?" + qs if qs else "")
    body = urllib.parse.urlencode(body_params) if body_params else None
    status, hdrs, txt = req(method, url, body=body, headers=extra, cookies=cookies)
    print(f"[{label}] {method} {path} devid={devid[:12]} status={status}")
    print(f"   allparam={allparam[:150]}")
    print(f"   sign={sign}")
    print(f"   resp: {txt[:400]}")
    print(f"   headers: zztk={hdrs.get('zztk')!r} cookie={hdrs.get('set-cookie','')[:40]}")
    return status, txt, hdrs

devid_a = "812A05E664D581B3F1C2D3E4A5B6C7D8"
cookie = "id58=fUZAK2rcg/+3/jacTbiLAg=="
sd = urllib.parse.quote('{"sessionId":"V1008250211aB3c"}')

print("=== 1) 主 search 全参 + 签名 (带 id58 cookie) ===")
test("/zz/transfer/search", "POST",
     {"keyword":"iphone","pagesize":"20","pagenum":"1","sessionStr":sd,
      "searcfilterhmove2zzsearch":"1","searchfrom":"1","init_from":"search",
      "searchPageSource":"1","pushcode":"0","fm":"0","usePgParam":"1",
      "requestmark":str(int(time.time()*1000)),"search_9_0_0":"B",
      "searchAccurateFilterAB":"2","recModelAB":"1","changeIntention":"0",
      "eventTrackExtMap":"{}","feedWord":"","keywordExtParam":"",
      "searchFullLifecycleParam":"","searchExtendParams":"",
      "searchStandardPropertiesAB":"A","b2cInfoCardAB":"A",
      "pageIdParams":"{}","activitytype":"","tabId":"","filterModuleServerParamsInput":"{}",
      "transparentParam":"","businessExtParam":"","areaId":""},
     {}, devid_a, cookie, "SEARCH-FULL")

print("\n=== 2) searchSuggest 带签名 + cookie ===")
test("/zz/transfer/searchSuggest", "POST", {"inputText":"iphone"}, {},
     devid_a, cookie, "SUGGEST")

print("\n=== 3) searchSuggest 带 sessionData + 签名 ===")
test("/zz/transfer/searchSuggest", "POST",
     {"inputText":"iphone","sessionData":sd},
     {}, devid_a, cookie, "SUGGEST-SD")

print("\n=== 4) 对照 getsearchword + 签名 ===")
test("/zz/transfer/getsearchword", "POST",
     {"abValue":"","pageNo":"1","from":"","sessionData":sd},
     {}, devid_a, cookie, "CTRL")
