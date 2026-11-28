# -*- coding: utf-8 -*-
"""抓取 api-boss-public 响应体 / mtp 页面 / mindgpt 403 拦截页"""
import httpx, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}

with httpx.Client(verify=False, follow_redirects=True, timeout=12, trust_env=False, headers=HEAD) as c:
    print("### api-boss-public 响应体")
    for p in ["/", "/api", "/health", "/env", "/oauth/token", "/login"]:
        r = c.get("https://api-boss-public.chehejia.com"+p)
        print("[%-12s] %d ct=%s body=%s" % (p, r.status_code, r.headers.get("content-type","")[:30], r.text[:200].replace("\n"," ")))

    print("\n### mtp.myoas.com 平台页面源码")
    for u in ["https://mtp.myoas.com/oppo-mobile-platform/", "https://mtp.myoas.com/"]:
        r = c.get(u)
        print("== %s => %d len=%d ct=%s ==" % (u, r.status_code, len(r.text), r.headers.get("content-type","")[:30]))
        print(r.text[:1500])
        print("---")

    print("\n### mindgpt actuator 403 内容（判断是否 WAF/网关）")
    r = c.get("https://mindgpt.chehejia.com/actuator")
    print("status=%d len=%d ct=%s" % (r.status_code, len(r.content), r.headers.get("content-type","")[:30]))
    m = re.search(rb'(<title[^>]*>.*?</title>|<h1[^>]*>.*?</h1>)', r.content, re.I|re.S)
    if m: print("HTML:", m.group(1).decode('utf-8','replace')[:200])
    print("server:", r.headers.get("server",""), "| x-*:", {k:v for k,v in r.headers.items() if k.lower().startswith("x-")})

    print("\n### open-apimarket-sandbox 412 内容")
    r = c.get("https://open-apimarket-sandbox.myoas.com/swagger-ui.html")
    print("status=%d len=%d" % (r.status_code, len(r.content)))
    m = re.search(rb'(<title[^>]*>.*?</title>|securityfs|waf)', r.content, re.I|re.S)
    if m: print("HTML:", m.group(1).decode('utf-8','replace')[:160])