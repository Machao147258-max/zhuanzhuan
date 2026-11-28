#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证 zztk 下发 + 输出完整响应头"""
import http.client, ssl, sys, io, gzip
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = "Dalvik/2.1.0 (Linux; U; Android 12; zhuanzhuan_12.13.0) okhttp/3.14.9"
HOST = "app.zhuanzhuan.com"

def show(name, method, path, headers, body=None):
    conn = http.client.HTTPSConnection(HOST, 443, timeout=20, context=ctx)
    conn.request(method, path, body=body, headers=headers)
    r = conn.getresponse()
    data = r.read()
    if (r.getheader("Content-Encoding") or "").lower() == "gzip":
        try: data = gzip.decompress(data)
        except Exception: pass
    print("=== %s %s -> %d" % (method, path, r.status))
    for k, v in r.getheaders():
        print("  %s: %s" % (k, v[:200]))
    print("  body[:120]:", data[:120])
    conn.close()
    return r.getheaders()

h = {"User-Agent": UA, "Accept-Encoding": "gzip"}
# 1. GET warmup (同 getsearchrecordv2)
show("warmup", "GET", "/zz/transfer/getsearchrecordv2?search1114AB=0", h)
# 2. POST getsearchword
show("getsearchword", "POST", "/zz/transfer/getsearchword",
     {"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded", "Accept-Encoding": "gzip"},
     "abValue=&pageNo=1&from=&sessionData=")
# 3. POST 一个签名接口看是否下发 zztk (searchSuggest 即使失败也看响应头)
show("searchSuggest", "POST", "/zz/transfer/searchSuggest",
     {"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded", "Accept-Encoding": "gzip"},
     "inputText=手机&sessionData=")