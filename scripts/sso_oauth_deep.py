# -*- coding: utf-8 -*-
"""SIAM OAuth 深入：jwks / token 端点行为 / redirect_uri 校验(无害)"""
import httpx, json, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0",
        "Accept": "application/json,text/html,*/*"}

with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    # 1. jwks
    r = c.get("https://sso.myoas.com/siam/.well-known/jwks")
    print("[jwks] %d ct=%s" % (r.status_code, r.headers.get("content-type","")))
    print(r.text[:800])
    print("="*66)
    # 2. token 端点 POST：无效 client 行为（不爆破，仅单次探测 client 枚举信号）
    for payload in [
        {"grant_type":"authorization_code","code":"__probe__","redirect_uri":"https://ogpcm.myoas.com/OPPOAccount/OauthCallBack","client_id":"ipd-plm-gpcm"},
        {"grant_type":"client_credentials","client_id":"ipd-plm-gpcm","client_secret":"__probe__"},
        {"grant_type":"authorization_code","code":"__probe__","redirect_uri":"https://x.example.com/cb","client_id":"unknown-client-zzz"},
    ]:
        try:
            rr = c.post("https://sso.myoas.com/siam/oauth2.0/token", data=payload)
            print("[token POST] %d ct=%s body=%s" % (rr.status_code, rr.headers.get("content-type",""), rr.text[:220].replace("\n"," ")))
        except Exception as e:
            print("[token POST] ERR %s" % type(e).__name__)
    print("="*66)
    # 3. 授权端点 redirect_uri 校验（无害域名，仅看是否放行/拒绝）
    from urllib.parse import quote
    for ru in ["https://evil.example.com/cb", "https://sso.myoas.com/evil", "https://ogpcm.myoas.com/OPPOAccount/OauthCallBack@evil.example.com"]:
        url = "https://sso.myoas.com/siam/oauth2.0/authorize?response_type=code&client_id=ipd-plm-gpcm&redirect_uri=" + quote(ru, safe="")
        rr = c.get(url)
        print("[authz ru=%s] %d loc=%s" % (ru, rr.status_code, rr.headers.get("location","")[:140]))
    print("="*66)
    # 4. OIDC 授权端点（不同路径）
    for path in ["/siam/oidc/authorize", "/siam/oidc/token", "/siam/oidc/profile", "/siam/oidc/logout"]:
        rr = c.get("https://sso.myoas.com"+path)
        print("[oidc] %-25s %d ct=%s loc=%s" % (path, rr.status_code, rr.headers.get("content-type","")[:30], rr.headers.get("location","")[:60]))
    # 5. auth-captcha 组件探测
    rr = c.get("https://sso.myoas.com/auth-captcha/dx-captcha/index.js")
    print("[dx-captcha] %d ct=%s len=%d" % (rr.status_code, rr.headers.get("content-type",""), len(rr.content)))
    print("="*66)
    # 6. 证书信息确认 sso 真实 IP 段
    import socket, ssl
    for h in ["sso.myoas.com","tms.myoas.com","ogpcm.myoas.com"]:
        try:
            ip = socket.getaddrinfo(h, 443, proto=socket.IPPROTO_TCP)[0][4][0]
            ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
            with ctx.wrap_socket(socket.socket(), server_hostname=h) as s:
                s.settimeout(8); s.connect((ip,443))
                cert = s.getpeercert(binary_form=True)
                import ssl as sslm
                import cryptography.x509 as x509
                c = x509.load_der_x509_certificate(cert)
                cn = c.subject.rfc4514_string(); sans = c.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
            print("[tls] %s -> %s | CN=%s | SAN=%s" % (h, ip, cn, ", ".join(sans.get_values())[:200]))
        except Exception as e:
            print("[tls] %s ERR %s: %s" % (h, type(e).__name__, e))