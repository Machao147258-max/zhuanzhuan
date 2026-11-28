#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A3/A4: 验证 id58 会话是否必需 + 全新匿名会话能否直接签名。

A3: 用免签接口获取全新 id58 (匿名), 配随机 deviceId + 完整签名 -> 主 search
A4: 完全不携带任何 Cookie -> 主 search
"""
import hashlib, json, sys, time
from urllib.parse import quote_plus, urlencode
import requests, urllib3
urllib3.disable_warnings()

SKIP_PARAM = {"logId","reqUid","logStr","clientIp","version","appType","token",
              "UPLOADED_LOGFILE_KEY","UPLOADED_LOGFILE_NAME","lat","lon",
              "headerMap","cookieMap","realUrl"}

def is_legal(s):
    if s is None or len(s) > 1024 or s in SKIP_PARAM:
        return False
    return all((c.isalnum() or c == '_') for c in s) and len(s) > 0

def get_sort_params(params):
    sb = ""
    for k in sorted(params.keys()):
        if k:
            sb += k + "=" + ("" if params.get(k) is None else str(params[k]))
    return quote_plus(sb, safe="-_.*")

def make_stream(payload, device_id):
    n, m = len(payload), len(device_id)
    return bytes(payload[(2*i) % n] ^ device_id[(2*i+1) % m] for i in range(n))

def native_get_sign(payload, device_id):
    data = payload.encode("utf-8"); did = device_id.encode("utf-8")
    stream = make_stream(data, did)
    return "%032x" % int.from_bytes(hashlib.md5(stream + b"smiletozz").digest(), "big")

def build_sign(headers, body_params, query_params, device_id, zztk=""):
    reqT = str(int(time.time() * 1000))
    m = {}
    for name in headers:
        if name.lower() == "cookie":
            continue
        if is_legal(name) and headers.get(name) is not None:
            m[name] = headers[name]
    m["zztk"] = zztk
    m["zzReqT"] = reqT
    for k, v in body_params.items():
        if is_legal(k) and v is not None and v != "null" and v != "undefined":
            m[k] = v
    for k, v in query_params.items():
        if is_legal(k) and v is not None and v != "null" and v != "undefined":
            m[k] = v
    all_param = "|".join(m.keys())
    sp = get_sort_params(m)
    sign = native_get_sign(sp, device_id) if sp else ""
    return all_param, sign, reqT, sp

def attack(url, body, query, device_id, cookie_str, method="POST", name=""):
    headers = {
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 12; HONOR SDY-AN00 Build/SKQ1.220521.001)",
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "Connection": "keep-alive",
        "Host": "app.zhuanzhuan.com",
        "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
    }
    all_param, sign, reqT, sp = build_sign(headers, body, query, device_id)
    final_url = url + ("?" if query else "") + urlencode(query)
    final_headers = dict(headers)
    if cookie_str:
        final_headers["Cookie"] = cookie_str
    final_headers["zzReqAllParam"] = all_param
    final_headers["zzReqSign"] = sign
    final_headers["zzReqT"] = reqT
    final_headers["zzht"] = "a_15"
    try:
        if method == "POST":
            r = requests.post(final_url, data=body, headers=final_headers, timeout=20, verify=False)
        else:
            r = requests.get(final_url, headers=final_headers, timeout=20, verify=False)
        try:
            j = r.json()
            rc = j.get("respCode", j.get("code", j.get("errno", "?")))
            preview = json.dumps(j, ensure_ascii=False)[:350]
            verdict = f"PASS(rc={rc})" if str(rc) in ("0","200","0000") else f"CODE={rc}"
        except Exception:
            verdict = f"HTTP{r.status_code} non-json"; preview = r.text[:200]
        print(f"[{verdict}] {name}")
        print(f"    cookie: {cookie_str[:60] if cookie_str else '(none)'}")
        print(f"    deviceId: {device_id}")
        print(f"    resp: {preview}")
    except Exception as e:
        print(f"[ERR] {name}: {e}")
    print()

if __name__ == "__main__":
    s = requests.Session()
    # 免签接口拿匿名会话 + 记录 set-cookie
    for probe in ["https://app.zhuanzhuan.com/api/getsearchword",
                  "https://app.zhuanzhuan.com/v2/warmup/cfg"]:
        try:
            rr = s.get(probe, headers={"User-Agent": "Dalvik/2.1.0 (Linux; U; Android 12; HONOR SDY-AN00)"}, timeout=15, verify=False)
            print("probe", probe, rr.status_code, "cookies:", dict(s.cookies))
        except Exception as e:
            print("probe err", probe, e)
    anon_cookie = "; ".join(f"{k}={v}" for k, v in s.cookies.items())
    print("anonymous session cookie:", anon_cookie or "(none)")
    print("=" * 60)

    rand_dev = "812A05E664D581B3F1C2D3E4A5B6C7D8"
    body = {"keyword": "iphone 13", "pagesize": "20", "usePgParam": "1",
            "requestmark": str(int(time.time()*1000)),
            "sessionStr": '{"pageName":"search","page":1}',
            "search_9_0_0": "B", "searchAccurateFilterAB": "2", "recModelAB": "1",
            "changeIntention": "0", "b2cInfoCardAB": "A", "searchStandardPropertiesAB": "1",
            "searchWord": "iphone 13"}
    url = "https://app.zhuanzhuan.com/zz/transfer/search"

    # A3: 全新匿将会话 id58 + 随机 deviceId
    attack(url, body, {}, rand_dev,
           anon_cookie, name="A3 fresh anon id58 + random devId")
    # A4: 无 Cookie 完全匿名 + 随机 deviceId
    attack(url, body, {}, rand_dev,
           "", name="A4 no cookie + random devId")