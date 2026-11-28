# -*- coding: utf-8 -*-
"""zz_sign_full3.py — 修正参数名后全参数+签名重测主 search / searchSuggest。
关键修正: areaid/sortpolicy/extendParams (对象字段名≠线上 key)。
"""
import sys, ssl, time, hashlib, http.client, urllib.parse, gzip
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
    sb = [f"{k}={m.get(k) or ''}" for k in sorted(m) if k]
    return urllib.parse.quote(''.join(sb), safe='')

def native_sign(sp, devid):
    if not sp or not devid:
        return ""
    b1 = sp.encode('utf-8'); b2 = devid.encode('utf-8'); n = len(b1)
    buf = bytearray(n)
    for i in range(n):
        buf[i] = b1[(2*i) % n] ^ b2[(2*i+1) % len(b2)]
    return hashlib.md5(bytes(buf) + b"smiletozz").hexdigest()

def build_sign(headers, zztk, body, query, devid):
    m = {}
    for k, v in headers.items():
        if k.lower() == "cookie" or not is_legal(k) or v is None:
            continue
        m[k] = v
    m["zztk"] = zztk
    zzreqt = str(int(time.time() * 1000)); m["zzReqT"] = zzreqt
    for k, v in body.items():
        if is_legal(k) and v is not None and v not in ("null", "undefined"):
            m[k] = v
    for k, v in query.items():
        if is_legal(k) and v is not None and v not in ("null", "undefined"):
            m[k] = v
    allparam = "|".join(m.keys())
    return allparam, native_sign(get_sort_params(m), devid), zzreqt

def req(method, path, body=None, headers=None, cookies=""):
    c = http.client.HTTPSConnection(HOST, 443, timeout=20, context=ssl._create_unverified_context())
    h = {"User-Agent": UA, "Accept-Encoding": "gzip"}
    if headers: h.update(headers)
    if cookies: h["Cookie"] = cookies
    c.request(method, path, body=body, headers=h)
    r = c.getresponse(); raw = r.read()
    if "gzip" in r.getheader("Content-Encoding", ""):
        try: raw = gzip.decompress(raw)
        except Exception: pass
    try: txt = raw.decode('utf-8', 'replace')
    except Exception: txt = repr(raw)
    hdrs = {k.lower(): v for k, v in r.getheaders()}
    c.close()
    return r.status, hdrs, txt

def test(label, path, body_params, query_params, devid, cookies=""):
    bh = {"Host": HOST, "Content-Type": "application/x-www-form-urlencoded"}
    ap, sign, zzreqt = build_sign(bh, "", body_params, query_params, devid)
    extra = {"zzReqAllParam": ap, "zzReqSign": sign, "zzReqT": zzreqt, "zzht": "a_15"}
    qs = urllib.parse.urlencode(query_params)
    url = path + ("?" + qs if qs else "")
    bd = urllib.parse.urlencode(body_params) if body_params else None
    status, hdrs, txt = req("POST", url, body=bd, headers=extra, cookies=cookies)
    print(f"[{label}] status={status}")
    print(f"   zzReqAllParam={ap}")
    print(f"   zzReqSign={sign}")
    print(f"   resp={txt[:500]}")
    return status, txt

devid = "812A05E664D581B3F1C2D3E4A5B6C7D8"
cookie = "id58=fUZAK2rcg/+3/jacTbiLAg=="
sd = '{"sessionId":"V1008250211aB3c"}'

# 完整主搜索参数(正确key)
search_params = {
    "keyword": "iphone", "pagenum": "1", "pagesize": "20",
    "usePgParam": "1", "searcfilterhmove2zzsearch": "1",
    "searchfrom": "1", "init_from": "search", "searchPageSource": "1",
    "pushcode": "0", "fm": "0", "requestmark": str(int(time.time()*1000)),
    "sessionStr": sd, "search_9_0_0": "B", "searchAccurateFilterAB": "2",
    "recModelAB": "1", "changeIntention": "0", "searchStandardPropertiesAB": "A",
    "b2cInfoCardAB": "A", "areaid": "", "sortpolicy": "",
    "activitytype": "", "tabId": "", "pageIdParams": "{}",
    "eventTrackExtMap": "{}", "feedWord": "",
    "keywordExtParam": "", "extendParams": "",
    "filterModuleServerParamsInput": "{}", "filtrateType": "",
    "transparentParam": "", "businessExtParam": "", "pgSuggestCate": "",
    "jumpUrlCateFilterParams": "", "searchFullLifecycleParam": "",
}

print("=== A) 主 search 全参(正确key) + 签名 + cookie ===")
test("SEARCH-A", "/zz/transfer/search", search_params, {}, devid, cookie)

print("\n=== B) 主 search 仅核心参数 + 签名 ===")
core = {k: v for k, v in search_params.items() if k in
        ("keyword","pagenum","pagesize","sessionStr","requestmark","usePgParam",
         "searcfilterhmove2zzsearch","searchfrom","init_from","searchPageSource",
         "pushcode","fm","search_9_0_0","searchAccurateFilterAB","recModelAB",
         "changeIntention","searchStandardPropertiesAB","b2cInfoCardAB")}
test("SEARCH-B", "/zz/transfer/search", core, {}, devid, cookie)

print("\n=== C) searchSuggest inputText+sessionData + 签名 + cookie ===")
test("SUGGEST-C", "/zz/transfer/searchSuggest",
     {"inputText": "iphone", "sessionData": sd}, {}, devid, cookie)

print("\n=== D) searchSuggest 仅 inputText + 签名 ===")
test("SUGGEST-D", "/zz/transfer/searchSuggest", {"inputText": "iphone"}, {}, devid, cookie)

print("\n=== E) 主 search GET 方式 + query 签名 ===")
test("SEARCH-E", "/zz/transfer/search", {}, {k: v for k, v in core.items()}, devid, cookie)