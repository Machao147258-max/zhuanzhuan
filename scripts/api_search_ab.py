#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""主搜索终极测试：补齐 b2cInfoCardAB + searchStandardPropertiesAB（AB配置值）"""
import http.client, ssl, json, time, random, sys, io, gzip
from urllib.parse import urlencode, quote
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
    if (r.getheader("Content-Encoding") or "").lower() == "gzip":
        try: data = gzip.decompress(data)
        except Exception: pass
    sc = r.getheader("Set-Cookie", "")
    conn.close()
    return r.status, data, sc

def main():
    # warmup 拿 cookie
    st, body, sc = req("GET", "/zz/transfer/getsearchrecordv2?search1114AB=0",
                       {"User-Agent": UA}, cookie="")
    cookie = ""
    for part in (sc or "").split(","):
        p = part.strip()
        if p.startswith("id58"):
            cookie = p.split(";")[0]
            break
    print("warmup:", st, "cookie:", cookie[:40])

    base = {"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded", "Accept-Encoding": "gzip"}
    sid = new_sid()
    session_str = json.dumps({"sessionId": sid}, separators=(",", ":"))

    def build(**over):
        p = {
            "keyword": "手机",
            "pagenum": "1",
            "pagesize": "20",
            "searcfilterhmove2zzsearch": "1",
            "searchfrom": "51",
            "init_from": "51",
            "searchPageSource": "8",
            "pushcode": "",
            "fm": "100021",
            "usePgParam": "1",
            "requestmark": str(int(time.time() * 1000)),
            "sessionStr": session_str,
            "search_9_0_0": "B",
            "searchAccurateFilterAB": "2",
            "keywordExtParam": "",
            "searchFullLifecycleParam": "",
            "searchExtendParams": "",
            "searchStandardPropertiesAB": "B",
            "recModelAB": "1",
            "changeIntention": "0",
            "b2cInfoCardAB": "A",
            "eventTrackExtMap": "{}",
            "feedWord": "",
            "areaId": "",
            "activitytype": "",
            "tabId": "",
            "pageIdParams": json.dumps({"refpagequery": "", "refpagetype": "", "refsubpageid": ""}, separators=(",", ":")),
            "filterModuleServerParamsInput": "{}",
            "transparentParam": "",
            "businessExtParam": "",
            "filtrateType": "",
        }
        p.update(over)
        return urlencode(p)

    # 变体矩阵：searchStandardPropertiesAB x b2cInfoCardAB
    mat = [
        dict(searchStandardPropertiesAB="B", b2cInfoCardAB="A"),
        dict(searchStandardPropertiesAB="A", b2cInfoCardAB="A"),
        dict(searchStandardPropertiesAB="1", b2cInfoCardAB="B"),
        dict(searchStandardPropertiesAB="0", b2cInfoCardAB="B"),
        dict(searchStandardPropertiesAB="B", b2cInfoCardAB=""),
        dict(searchStandardPropertiesAB="", b2cInfoCardAB="A"),
    ]
    for i, ov in enumerate(mat):
        st, body, sc = req("POST", "/zz/transfer/search", base, build(**ov), cookie)
        txt = body[:160].decode('utf-8', errors='replace')
        print("[%d] %s -> %d | %s" % (i, ov, st, txt))
        time.sleep(0.3)

if __name__ == "__main__":
    main()