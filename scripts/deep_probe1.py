# -*- coding: utf-8 -*-
"""deep_probe1.py — esign(裸nginx) / tms(Laravel) / ogpcm(OPPOAccount) 深探"""
import httpx, re, json, concurrent.futures as cf

HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0",
        "Accept-Language": "zh-CN,zh;q=0.9"}

def g(url, follow=True, timeout=10):
    try:
        with httpx.Client(verify=False, follow_redirects=follow, timeout=timeout, trust_env=False, headers=HEAD) as c:
            r = c.get(url)
            return r
    except Exception as e:
        return ("ERR", type(e).__name__, str(e)[:80])

def dump(r, name, maxb=2500):
    if isinstance(r, tuple):
        print("[%s] %s %s" % (name, r[1], r[2])); return
    print("="*70)
    print("[%s] %d %s %s" % (name, r.status_code, r.url, r.headers.get("server","")))
    for h in ("content-type","x-powered-by","set-cookie","location","x-aspnet-version","x-application-context","www-authenticate"):
        if r.headers.get(h): print("  H %s: %s" % (h, r.headers[h][:150]))
    m = re.search(rb'<title[^>]*>(.*?)</title>', r.content, re.I|re.S)
    if m: print("  TITLE: %s" % m.group(1).decode('utf-8','replace').strip()[:120])
    print("  BODY[%d]: %s" % (len(r.content), r.content[:maxb].decode('utf-8','replace').strip()[:maxb]))

# esign: 根路径 + 常见入口
for p in ["/", "/index.html", "/nginx_status", "/favicon.ico", "/api/", "/actuator/", "/swagger-ui.html"]:
    dump(g("https://esign.myoas.com"+p, follow=False), "esign"+p, 800)

print("\n\n" + "#"*70)
# tms: Laravel 特征路径
for p in ["/", "/telescope", "/_ignition/health-check", "/api/", "/api/v1/", "/login", "/graphql", "/.env"]:
    dump(g("https://tms.myoas.com"+p, follow=False), "tms"+p, 900)

print("\n\n" + "#"*70)
# ogpcm: OPPOAccount 登录面
for p in ["/", "/OPPOAccount/Login", "/OPPOAccount/", "/api/Account/Login", "/swagger/index.html"]:
    dump(g("https://ogpcm.myoas.com"+p, follow=False), "ogpcm"+p, 900)