# -*- coding: utf-8 -*-
"""sso OIDC 配置 + login 页抓取"""
import httpx, re, json, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0",
        "Accept": "application/json,text/html,*/*"}

with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    # 1. OIDC 配置
    r = c.get("https://sso.myoas.com/siam/.well-known/openid-configuration")
    print("[oidc] %d ct=%s" % (r.status_code, r.headers.get("content-type","")))
    print(r.text[:2000])
    print("\n" + "="*66)
    # 2. login 页（粗：跟一次重定向看登录表单）
    r2 = c.get("https://sso.myoas.com/siam/login?service=https://sso.myoas.com/siam/oauth2.0/callbackAuthorize?oauth20_callbackUrl%3Dhttps://ogpcm.myoas.com/OPPOAccount/OauthCallBack")
    print("[login] %d loc=%s ct=%s len=%d" % (r2.status_code, r2.headers.get("location","")[:160], r2.headers.get("content-type",""), len(r2.content)))
    body = r2.content.decode('utf-8','replace')
    for kw in ("action=", '<form', "username", "password", "captcha", "client_id", "service", "name=\"", "error"):
        for m in re.finditer(re.escape(kw), body, re.I):
            s = max(0, m.start()-40); e = min(len(body), m.end()+90)
            print("KW[%s]: ...%s..." % (kw, body[s:e].replace("\n"," ").replace("\r","")))
            break
    print("\n" + "="*66)
    # 3. 常见 SIAM 端点探测（CAS 风格）
    for p in ["/siam/login", "/siam/logout", "/siam/cas/login", "/siam/cas/serviceValidate",
              "/siam/oauth2.0/token", "/siam/oauth2.0/userinfo", "/siam/oauth2.0/jwks",
              "/siam/jwks", "/siam/actuator", "/siam/manage", "/siam/"]:
        try:
            rr = c.get("https://sso.myoas.com"+p)
            tag = p
            print("[siam] %-45s %d ct=%s loc=%s" % (tag, rr.status_code, rr.headers.get("content-type","")[:30], rr.headers.get("location","")[:80]))
        except Exception as e:
            print("[siam] %-45s ERR %s" % (p, type(e).__name__))