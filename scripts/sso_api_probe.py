# -*- coding: utf-8 -*-
"""sso+api 探测：sso.myoas.com OAuth 面 + tms /api/ 接口枚举(403/404 区分)"""
import httpx, re, json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0",
        "Accept-Language": "zh-CN,zh;q=0.9"}

def g(url, timeout=10):
    try:
        with httpx.Client(verify=False, follow_redirects=False, timeout=timeout, trust_env=False, headers=HEAD) as c:
            return c.get(url)
    except Exception as e:
        return ("ERR", type(e).__name__)

def brief(r, tag):
    if isinstance(r, tuple):
        print("[%s] %s %s" % (tag, r[0], r[1])); return
    loc = r.headers.get("location","")
    ct = r.headers.get("content-type","")
    print("[%s] %d loc=%s ct=%s" % (tag, r.status_code, loc[:180], ct[:60]))

print("="*66)
print("### sso.myoas.com OAuth 面")
for p in ["/", "/siam/oauth2.0/authorize", "/siam/oauth2.0/authorize?response_type=code&client_id=ipd-plm-gpcm&redirect_uri=https://ogpcm.myoas.com/OPPOAccount/OauthCallBack",
          "/siam/oauth2.0/token", "/siam/.well-known/openid-configuration", "/connect/authorize"]:
    brief(g("https://sso.myoas.com"+p), "sso"+p[:40])

print("\n" + "="*66)
print("### tms /api/ 枚举 (403=存在, 404=不存在)")
# 先测基线：随机路径看默认响应
base = "https://tms.myoas.com"
r = g(base + "/api/__probe_txt__")
brief(r, "baseline-random")
apis = ["token", "auth", "login", "user", "users", "account", "order", "orders", "shipment", "shipments",
        "transport", "transportation", "carrier", "drivers", "vehicles", "vehicle", "waybill", "waybills",
        "quote", "quotes", "customer", "customers", "report", "reports", "upload", "file", "files",
        "search", "query", "notification", "message", "config", "settings", "health", "version", "info",
        "common", "dict", "dictionary", "area", "region", "route", "routes", "stop", "stops",
        "load", "loads", "consignee", "shipper", "warehouse", "inventory", "api-docs", "swagger"]
for a in apis:
    rr = g(base + "/api/" + a)
    if isinstance(rr, tuple):
        print("[%s] %s" % (a, rr[1]))
    elif rr.status_code != 404:
        print("[%s] %d loc=%s" % (a, rr.status_code, rr.headers.get("location","")[:60]))

print("\n" + "="*66)
print("### sso.myoas.com 补充：根页面/证书/其他服务端口")
# sso 可能还有其它子域服务，先看根页面是否有登录表单
r = g("https://sso.myoas.com/", timeout=8)  # follow=False 已测，再看一次跟随
try:
    with httpx.Client(verify=False, follow_redirects=True, timeout=10, trust_env=False, headers=HEAD) as c:
        rr = c.get("https://sso.myoas.com/")
    print("final=%d url=%s ct=%s len=%d" % (rr.status_code, rr.url, rr.headers.get("content-type",""), len(rr.content)))
    m = re.search(rb'<title[^>]*>(.*?)</title>', rr.content, re.I|re.S)
    if m: print("TITLE:", m.group(1).decode('utf-8','replace').strip()[:100])
    for kw in (b'login', b'username', b'password', b'client_id', b'oauth'):
        idx = rr.content.lower().find(kw)
        if idx>=0: print("KW %s @ %d: %s" % (kw.decode(), idx, rr.content[max(0,idx-60):idx+80].decode('utf-8','replace').replace(chr(10),' ')))
except Exception as e:
    print("follow ERR", type(e).__name__)