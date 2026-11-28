#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主搜索带 zzReqT / zzht header 重测 —— 验证服务端是否要求签名头族"""
import http.client, ssl, json, time, random, sys, io, gzip
from urllib.parse import urlencode
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HOST = "app.zhuanzhuan.com"
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = "Dalvik/2.1.0 (Linux; U; Android 12; zhuanzhuan_12.13.0) okhttp/3.14.9"

def new_sid():
    today = time.strftime("%y%m%d")
    rand = ''.join(random.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz") for _ in range(4))
    return "V1008" + today + rand

def req(method, path, headers, body=None, cookie=""):
    h = dict(headers)
    if cookie: h["Cookie"] = cookie
    conn = http.client.HTTPSConnection(HOST, 443, timeout=20, context=ctx)
    conn.request(method, path, body=body, headers=h)
    r = conn.getresponse()
    data = r.read()
    if (r.getheader("Content-Encoding") or "").lower() == "gzip":
        try: data = gzip.decompress(data)
        except Exception: pass
    conn.close()
    return r.status, data, r.getheaders()

def main():
    # warmup 拿 cookie
    st, body, hdrs = req("GET", "/zz/transfer/getsearchrecordv2?search1114AB=0", {"User-Agent": UA})
    cookie = ""
    for k, v in hdrs:
        if k.lower() == "set-cookie" and v.strip().startswith("id58"):
            cookie = v.split(";")[0]; break
    print("warmup:", st, "cookie:", cookie[:45])

    sid = new_sid()
    session_str = json.dumps({"sessionId": sid}, separators=(",", ":"))
    p = {
        "keyword": "手机", "pagenum": "1", "pagesize": "20",
        "searcfilterhmove2zzsearch": "1", "searchfrom": "51", "init_from": "51",
        "searchPageSource": "8", "pushcode": "", "fm": "100021", "usePgParam": "1",
        "requestmark": str(int(time.time() * 1000)), "sessionStr": session_str,
        "search_9_0_0": "B", "searchAccurateFilterAB": "2", "keywordExtParam": "",
        "searchFullLifecycleParam": "", "searchExtendParams": "",
        "searchStandardPropertiesAB": "B", "recModelAB": "1", "changeIntention": "0",
        "b2cInfoCardAB": "A", "eventTrackExtMap": "{}", "feedWord": "", "areaId": "",
        "activitytype": "", "tabId": "",
        "pageIdParams": json.dumps({"refpagequery": "", "refpagetype": "", "refsubpageid": ""}, separators=(",", ":")),
        "filterModuleServerParamsInput": "{}", "transparentParam": "", "businessExtParam": "", "filtrateType": "",
    }
    body = urlencode(p)
    now = str(int(time.time() * 1000))

    variants = [
        ("no-sig-headers", {}),
        ("zzReqT-only", {"zzReqT": now}),
        ("zzReqT+zzht", {"zzReqT": now, "zzht": "a_15"}),
        ("zzReqT+UA-other", {"zzReqT": now, "X-ZZ-Client": "android", "zzht": "a_15"}),
        ("allheaders", {"zzReqT": now, "zzht": "a_15", "Accept": "application/json", "X-Requested-With": "com.zhuanzhuan"}),
    ]
    base = {"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded", "Accept-Encoding": "gzip"}
    for name, extra in variants:
        h = dict(base); h.update(extra)
        st, data, hdrs = req("POST", "/zz/transfer/search", h, body, cookie)
        txt = data[:140].decode('utf-8', errors='replace')
        print("[%s] -> %d | %s" % (name, st, txt))
        time.sleep(0.3)

if __name__ == "__main__":
    main()