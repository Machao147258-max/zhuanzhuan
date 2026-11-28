#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""searchSuggest + 主search 综合测试：
1. 先 warmup 拿 id58 Cookie
2. searchSuggest: inputText + sessionData(完整JSON) + Cookie
3. 主 search: 全参数 + pageIdParams 合法JSON + Cookie
"""
import http.client, ssl, json, time, random, string, sys, io, gzip
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

HOST = "app.zhuanzhuan.com"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

UA = "Dalvik/2.1.0 (Linux; U; Android 12; zhuanzhuan_12.13.0) okhttp/3.14.9"

def new_sid():
    today = time.strftime("%y%m%d")
    rand = ''.join(random.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz") for _ in range(4))
    return "V1008" + today + rand

def req(method, path, headers, body=None, cookie=""):
    h = dict(headers)
    if cookie:
        h["Cookie"] = cookie
    conn = http.client.HTTPSConnection(HOST, 443, timeout=20, context=ctx)
    conn.request(method, path, body=body, headers=h)
    r = conn.getresponse()
    data = r.read()
    if r.getheader("Content-Encoding", "").lower() == "gzip":
        try:
            data = gzip.decompress(data)
        except Exception:
            pass
    sc = r.getheader("Set-Cookie", "")
    conn.close()
    return r.status, dict(r.getheaders()), data, sc

def main():
    out = sys.stdout
    sid = new_sid()
    session_data = json.dumps({"sessionId": sid}, separators=(",", ":"))
    base = {"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded", "Accept-Encoding": "gzip"}

    # 1. warmup
    st, hdr, body, sc = req("GET", "/zz/transfer/getsearchrecordv2?search1114AB=0", base, cookie="")
    cookie = ""
    for part in (sc or "").split(","):
        if "id58" in part:
            cookie = part.split(";")[0]
            break
    if not cookie and "id58" in str(hdr):
        cookie = (sc or "").split(";")[0]
    print("== warmup ==", st, "cookie:", cookie, "len:", len(body))
    print("warmup body:", body[:150].decode('gbk', errors='replace'))

    # 2. searchSuggest with cookie
    forms = [
        # (name, body)
        ("sug-a", "inputText=%E6%89%8B%E6%9C%BA&sessionData=" + __import__('urllib.parse', fromlist=['quote']).quote(session_data)),
        ("sug-b", "inputText=%E6%89%8B%E6%9C%BA&sessionData=" + session_data),
        ("sug-c", "inputText=%E4%B9%B0%E6%89%8B%E6%9C%BA&sessionData=" + session_data),
        ("sug-d", "inputText=iphone&sessionData=" + session_data),
    ]
    for name, fbody in forms:
        st, hdr, body, sc = req("POST", "/zz/transfer/searchSuggest", base, fbody, cookie)
        print("== %s ==" % name, st, "len:", len(body), "|", body[:120].decode('gbk', errors='replace'))
        time.sleep(0.4)

    # 3. 主 search full params + valid pageIdParams JSON
    sid2 = new_sid()
    session_str = json.dumps({"sessionId": sid2}, separators=(",", ":"))
    params = {
        "keyword": "手机",
        "pagenum": "1",
        "pagesize": "20",
        "searcfilterhmove2zzsearch": "1",
        "searchfrom": "",
        "init_from": "",
        "searchPageSource": "",
        "pushcode": "",
        "fm": "",
        "usePgParam": "1",
        "requestmark": str(int(time.time() * 1000)),
        "sessionStr": session_str,
        "search_9_0_0": "B",
        "searchAccurateFilterAB": "2",
        "keywordExtParam": "",
        "searchFullLifecycleParam": "",
        "searchExtendParams": "",
        "searchStandardPropertiesAB": "",
        "recModelAB": "1",
        "changeIntention": "0",
        "pageIdParams": json.dumps({"refpagequery": "", "refpagetype": "", "refsubpageid": ""}, separators=(",", ":")),
        "filterModuleServerParamsInput": "{}",
        "eventTrackExtMap": "{}",
        "feedWord": "",
        "areaId": "",
        "activitytype": "",
        "tabId": "",
    }
    fbody = __import__('urllib.parse', fromlist=['urlencode']).urlencode(params)
    st, hdr, body, sc = req("POST", "/zz/transfer/search", base, fbody, cookie)
    print("== main search (full+valid pageIdParams) ==", st, "len:", len(body), "|", body[:300].decode('gbk', errors='replace'))

    # 3b. pageIdParams={}
    params2 = dict(params); params2["pageIdParams"] = "{}"
    fbody2 = __import__('urllib.parse', fromlist=['urlencode']).urlencode(params2)
    st, hdr, body, sc = req("POST", "/zz/transfer/search", base, fbody2, cookie)
    print("== main search (pageIdParams={}) ==", st, "len:", len(body), "|", body[:300].decode('gbk', errors='replace'))

if __name__ == "__main__":
    main()