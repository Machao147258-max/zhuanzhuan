# -*- coding: utf-8 -*-
"""sso.myoas.com OIDC authorize redirect_uri 校验测试（只读，不交换 code）"""
import httpx, sys, re, urllib.parse
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}

BASE = "https://sso.myoas.com/siam/oauth2.0/authorize"
redirs = [
 ("https://isp.myoas.com/", "同域回跳(对照)"),
 ("https://evil.com/", "黑名单惯例外域"),
 ("https://evil.com@isp.myoas.com/", "userinfo 混淆 @"),
 ("https://isp.myoas.com.evil.com/", "前缀混淆"),
 ("https://isp.myoas.com/\\@evil.com", "反斜杠混淆"),
 ("//evil.com/", "协议相对"),
 ("https://evil.com%2F%2Fisp.myoas.com", "编码混淆"),
 ("https://evil.com/?x=https://isp.myoas.com", "参数内嵌"),
]

with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    for ru, desc in redirs:
        # 尝试已知 client（gsrm-dev），未知 client 可能直接报错，先看行为
        p = {"client_id":"gsrm-dev", "response_type":"code", "redirect_uri":ru, "scope":"openid"}
        try:
            r = c.get(BASE, params=p)
            loc = r.headers.get("location","")
            body = r.text[:140].replace("\n"," ")
            tag = ""
            if r.status_code in (301,302,303) and loc:
                tag = " <<< REDIRECT-> " + loc[:80]
            elif "login" in r.text or "Error" in r.text or "error" in r.text:
                tag = " (render/login/error page)"
            print("[%3d] %-28s %-34s loc=%s%s" % (r.status_code, desc, ru[:32], loc[:60], tag))
            print("      body:", body)
        except Exception as e:
            print("[ERR] %-28s %s" % (desc, type(e).__name__))

    # 无 client_id 时基线的行为（区分 client 校验与 redirect 校验）
    print("\n### 基线：无 client_id")
    r = c.get(BASE, params={"response_type":"code","redirect_uri":"https://x.com/"})
    print("status=%d loc=%s body=%s" % (r.status_code, r.headers.get("location","")[:80], r.text[:120].replace("\n"," ")))
    print("\n### OIDC 端点（对照 issuer 行为）")
    for ep in ["/siam/.well-known/openid-configuration"]:
        r = c.get("https://sso.myoas.com"+ep)
        print("[%s] %d ct=%s len=%d" % (ep, r.status_code, r.headers.get("content-type","")[:25], len(r.content)))