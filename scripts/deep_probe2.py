# -*- coding: utf-8 -*-
"""深挖 mtp.myoas.com /oppo-mobile-platform/ 与 chehejia LIFE 三域"""
import httpx, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0",
        "Accept-Language": "zh-CN,zh;q=0.9"}

with httpx.Client(verify=False, follow_redirects=True, timeout=12, trust_env=False, headers=HEAD) as c:
    # --- mtp 平台 ---
    print("### mtp.myoas.com 平台")
    for u in ["https://mtp.myoas.com/oppo-mobile-platform/",
              "https://mtp.myoas.com/oppo-mobile-platform/index.html",
              "https://mtp.myoas.com/oppo-mobile-platform/api/"]:
        try:
            r = c.get(u)
            t = (re.search(rb'<title[^>]*>(.*?)</title>', r.content, re.I|re.S) or [None,b""])[1].decode('utf-8','replace')[:60]
            print("[%s] %d len=%d title=%s" % (u.split('.com')[1][:40], r.status_code, len(r.content), t))
            if r.status_code == 200 and len(r.content) < 60000:
                # 看是否有 api 路径/js/路由
                for kw in ("/api/", "swagger", "vue", "react", "spring", "gateway"):
                    if kw in r.text.lower():
                        i = r.text.lower().find(kw)
                        print("    KW[%s]: %s" % (kw, r.text[max(0,i-40):i+100].replace("\n"," ")[:140]))
        except Exception as e:
            print("ERR", u, type(e).__name__)

    # --- chehejia LIFE 域 ---
    print("\n### chehejia LIFE 域：常见路径探测")
    for host in ["mindgpt.chehejia.com", "api-boss-public.chehejia.com", "authenticate.chehejia.com"]:
        for p in ["/", "/api", "/api/v1", "/health", "/actuator", "/swagger-ui.html", "/v2/api-docs", "/v3/api-docs",
                  "/doc.html", "/login", "/oauth/token", "/metrics", "/env"]:
            try:
                r = c.get("https://"+host+p, follow_redirects=False)
                ct = r.headers.get("content-type","")[:25]
                if r.status_code not in (404,) or "json" in ct:
                    print("[%s %-18s] %d ct=%s loc=%s len=%d" % (host.split('.')[0], p, r.status_code, ct, r.headers.get("location","")[:50], len(r.content)))
            except Exception as e:
                print("[%s %-18s] ERR %s" % (host.split('.')[0], p, type(e).__name__))
                break

    # --- open-apimarket-sandbox 路径 ---
    print("\n### open-apimarket-sandbox")
    for p in ["/", "/api", "/swagger-ui.html", "/v2/api-docs", "/actuator", "/gateway", "/login"]:
        try:
            r = c.get("https://open-apimarket-sandbox.myoas.com"+p, follow_redirects=False)
            print("[%-20s] %d ct=%s loc=%s len=%d" % (p, r.status_code, r.headers.get("content-type","")[:25], r.headers.get("location","")[:50], len(r.content)))
        except Exception as e:
            print("[%-20s] ERR %s" % (p, type(e).__name__))