#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""转转主 search 完整签名链直测 v5 —— SignInterceptor 全量复刻。

签名链 (100% 还原):
1. map 构建 (LinkedHashMap 插入序):
   headers(排除 cookie / isLegal / skipParam) -> zztk(loadZZTK) -> zzReqT(ms) -> body params -> url query
2. zzReqAllParam = 插入序 key 逐个 + '|', 去尾 '|' (a.p1(sb,1)=deleteCharAt(len-1))
3. zzReqSign = getSortParams(map) = sorted key k=v 无分隔拼接 -> URLEncoder(quote_plus safe='-_.*') -> native XOR+MD5('smiletozz')
4. headers 加: zzReqAllParam / zzReqSign / zzReqT / zzht=a_15
5. Cookie: id58=3F2+NGrcqtIzy4r3IcsOAg==; tk=418ED8FB2AA91B81CF03719079BEB69C; goods-token=...; idzz=...

服务端校验: 从 Cookie tk 取 deviceId, 用收到的 headers(body/query) 重建 map -> 同算法复算比对。
"""
import hashlib, json, sys, time
from urllib.parse import quote_plus, urlencode
try:
    import requests
except ImportError:
    print("NO REQUESTS"); sys.exit(1)

SALT = b"smiletozz"
DEVICE_ID = "418ED8FB2AA91B81CF03719079BEB69C"          # = tk cookie = ZHUANZHUAN_UNIQUE_ID
ID58 = "3F2+NGrcqtIzy4r3IcsOAg=="
GOODS_TOKEN = '"ae33c9139df4edd432f6d7c6815fefe2,Xypz8fqS2+DV+quua3umqwOVYFM1yNkSpk/RS0mPgXgLi++iqKrr4JALV8R0rpa+/lx8FGWc5etVqWfQWpCsSw=="'
IDZZ = "RfgQKGrcqs+0FRRwWjhTAg=="

SKIP_PARAM = {"logId","reqUid","logStr","clientIp","version","appType","token",
              "UPLOADED_LOGFILE_KEY","UPLOADED_LOGFILE_NAME","lat","lon",
              "headerMap","cookieMap","realUrl"}

def is_legal(s):
    if s is None or len(s) > 1024 or s in SKIP_PARAM:
        return False
    # Character.isUnicodeIdentifierPart 近似: 字母数字下划线(中文等也算, 但 header 名仅 ASCII 字母数字_)
    return all((c.isalnum() or c == '_') for c in s) and len(s) > 0

def get_sort_params(params):
    sb = ""
    for k in sorted(params.keys()):
        if k:
            v = params.get(k)
            sb += k + "=" + ("" if v is None else str(v))
    return quote_plus(sb, safe="-_.*")

def make_stream(payload, device_id):
    n, m = len(payload), len(device_id)
    return bytes(payload[(2*i) % n] ^ device_id[(2*i+1) % m] for i in range(n))

def native_get_sign(payload, device_id):
    data = payload.encode("utf-8"); did = device_id.encode("utf-8")
    stream = make_stream(data, did)
    return "%032x" % int.from_bytes(hashlib.md5(stream + SALT).digest(), "big")

def build_sign(headers, body_params, query_params, zztk=""):
    """复刻 SignInterceptor.intercept: 返回 (allParam, sign, reqT)。"""
    reqT = str(int(time.time() * 1000))
    m = {}  # LinkedHashMap
    # 1) headers: 排除 cookie; isLegal; 非空
    for name in headers:
        if name.lower() == "cookie":
            continue
        if is_legal(name) and headers.get(name) is not None:
            m[name] = headers[name]
    # 2) zztk (loadZZTK: prefs local_use_only_value, 未生成 -> "")
    m["zztk"] = zztk
    # 3) zzReqT
    m["zzReqT"] = reqT
    # 4) body params (form-urlencoded -> 按 URL query 解析)
    for k, v in body_params.items():
        if is_legal(k) and v is not None and v != "null" and v != "undefined":
            m[k] = v
    # 5) url query
    for k, v in query_params.items():
        if is_legal(k) and v is not None and v != "null" and v != "undefined":
            m[k] = v
    # getGenerateSignParam: 插入序 key + '|' 去尾
    keys = list(m.keys())
    all_param = "|".join(keys)  # key1|key2|... (无尾|, 与 a.p1(sb,1) 一致)
    # getSortParams + native
    sp = get_sort_params(m)
    sign = native_get_sign(sp, DEVICE_ID) if sp else ""
    return all_param, sign, reqT, sp

def main():
    url = "https://app.zhuanzhuan.com/zz/transfer/search"
    # 主 search 参数集 (齐全)
    body = {
        "keyword": "iphone 13",
        "pagesize": "20",
        "usePgParam": "1",
        "requestmark": str(int(time.time()*1000)),
        "sessionStr": "{\"pageName\":\"search\",\"page\":1}",
        "search_9_0_0": "B",
        "searchAccurateFilterAB": "2",
        "recModelAB": "1",
        "changeIntention": "0",
        "b2cInfoCardAB": "A",
        "searchStandardPropertiesAB": "1",
        "searchWord": "iphone 13",
    }
    query = {}
    headers = {
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 12; HONOR SDY-AN00 Build/SKQ1.220521.001)",
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "Connection": "keep-alive",
        "Host": "app.zhuanzhuan.com",
        "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
    }
    cookie = f"id58={ID58}; tk={DEVICE_ID}; idzz={IDZZ}; goods-token={GOODS_TOKEN}; app-os=android; brand=HONOR; model=SDY-AN00; networktype=WIFI; v=12.18.5; t=15; zz_t=15"

    all_param, sign, reqT, sp = build_sign(headers, body, query)
    final_headers = dict(headers)
    final_headers["Cookie"] = cookie
    final_headers["zzReqAllParam"] = all_param
    final_headers["zzReqSign"] = sign
    final_headers["zzReqT"] = reqT
    final_headers["zzht"] = "a_15"
    final_headers["Content-Length"] = str(len(urlencode(body)))

    print("=== SIGN CHAIN ===")
    print("zzReqAllParam:", all_param)
    print("zzReqT:", reqT)
    print("sortParams:", sp)
    print("zzReqSign :", sign)
    print("URL:", url + "?" + urlencode(query))
    print("--- request headers ---")
    for k, v in final_headers.items():
        print(f"  {k}: {v[:80] if len(str(v))>80 else v}")
    print("--- body ---")
    print(" ", urlencode(body)[:200])

    r = requests.post(url, data=body, headers=final_headers, timeout=20,
                      verify=False)
    print("\n=== RESPONSE ===")
    print("status:", r.status_code)
    for hk, hv in r.headers.items():
        print(f"  {hk}: {hv}")
    try:
        j = r.json()
        print("json:", json.dumps(j, ensure_ascii=False)[:1200])
    except Exception:
        print("body:", r.text[:800])

if __name__ == "__main__":
    main()