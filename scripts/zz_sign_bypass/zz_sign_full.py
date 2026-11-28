# -*- coding: utf-8 -*-
"""zz_sign_full.py — 完整复现 SignInterceptor + SignUtil + native 签名算法，在线测试主 search/searchSuggest。
签名公式: sign = MD5( XOR(getSortParams_utf8, deviceId_utf8) + b"smiletozz" )
   getSortParams = 排序 key → k=v 拼接 → URLEncoder(UTF-8)
   zzReqAllParam = 插入顺序 key|key|... 去尾|
"""
import sys, ssl, time, hashlib, http.client, urllib.parse, random, string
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
    """SignUtil.getSortParams: 排序 key → k=v 拼接 → URLEncoder(UTF-8)"""
    sb = []
    for k in sorted(m.keys()):
        if k:
            sb.append(f"{k}={m.get(k) or ''}")
    s = ''.join(sb)
    return urllib.parse.quote(s, safe='')  # URLEncoder 行为近似

def native_sign(sort_params, devid):
    """libsignLib.so getSign: XOR + smiletozz + MD5"""
    if not sort_params or not devid:
        return ""
    b1 = sort_params.encode('utf-8')
    b2 = devid.encode('utf-8')
    n = len(b1)
    buf = bytearray(n)
    for i in range(n):
        buf[i] = b1[(2*i) % n] ^ b2[(2*i+1) % len(b2)]
    out = bytes(buf) + b"smiletozz"
    return hashlib.md5(out).hexdigest()

def build_sign(headers, zztk, body_params, query_params, devid):
    """按 SignInterceptor 顺序组装 map"""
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
        if is_legal(k) and v is not None and v != "null" and v != "undefined":
            m[k] = v
    for k, v in query_params.items():
        if is_legal(k) and v is not None and v != "null" and v != "undefined":
            m[k] = v
    # zzReqAllParam
    allparam = "|".join(m.keys())
    # getSortParams + sign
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
    try:
        raw = raw.decode('utf-8', 'replace')
    except Exception:
        pass
    hdrs = {k.lower(): v for k, v in r.getheaders()}
    c.close()
    return r.status, hdrs, raw

def test(path, method, body_params, query_params, devid, cookies=""):
    base_headers = {"Host": HOST, "Content-Type": "application/x-www-form-urlencoded"}
    m, allparam, sign, zzreqt = build_sign(base_headers, "", body_params, query_params, devid)
    extra = {"zzReqAllParam": allparam, "zzReqSign": sign, "zzReqT": zzreqt, "zzht": "a_15"}
    qs = urllib.parse.urlencode(query_params) if query_params else ""
    url = path + ("?" + qs if qs else "")
    body = urllib.parse.urlencode(body_params) if body_params else None
    status, hdrs, raw = req(method, url, body=body, headers=extra, cookies=cookies)
    print(f"[{method} {path} devid={devid[:16]}...] status={status} len={len(raw) if isinstance(raw,str) else 0}")
    print(f"   resp: {raw[:300]!r}")
    return status, raw

devid_a = "".join(random.choice(string.hexdigits[:16]) for _ in range(32)).upper()
devid_b = "testdeviceid0123456789"
cookie = "id58=fUZAK2rcg/+3/jacTbiLAg=="

print("=== 1) 主 search + 随机deviceId + 签名 ===")
test("/zz/transfer/search", "POST", {"keyword": "iphone", "pagesize": "20"}, {}, devid_a, "")

print("\n=== 2) 主 search + 随机deviceId + 签名 + id58 cookie ===")
test("/zz/transfer/search", "POST", {"keyword": "iphone", "pagesize": "20"}, {}, devid_a, cookie)

print("\n=== 3) searchSuggest + 签名 + cookie ===")
test("/zz/transfer/searchSuggest", "POST", {"inputText": "iphone"}, {}, devid_a, cookie)

print("\n=== 4) 对照 getsearchword + 签名 (应仍成功) ===")
sd = urllib.parse.quote('{"sessionId":"V1008250211aB3c"}')
test("/zz/transfer/getsearchword", "POST", {"abValue": "", "pageNo": "1", "from": "", "sessionData": sd}, {}, devid_a, cookie)

print("\n=== 5) searchSuggest + 对拍deviceId + 签名 ===")
test("/zz/transfer/searchSuggest", "POST", {"inputText": "iphone"}, {}, devid_b, cookie)