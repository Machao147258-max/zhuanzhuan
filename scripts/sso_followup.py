# -*- coding: utf-8 -*-
"""抓 oidc/token 500 响应体 + authorize 完整 location + TLS 证书 SAN"""
import httpx, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}
with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    # 1. oidc/token 500 body
    r = c.get("https://sso.myoas.com/siam/oidc/token")
    print("[oidc/token GET] %d ct=%s len=%d" % (r.status_code, r.headers.get("content-type",""), len(r.content)))
    txt = r.text[:1500]
    print(txt.replace("\n"," ")[:1200])
    print("="*66)
    # 2. 完整 location：带 @ 混淆 redirect_uri
    from urllib.parse import quote
    ru = "https://ogpcm.myoas.com/OPPOAccount/OauthCallBack@evil.example.com"
    url = "https://sso.myoas.com/siam/oauth2.0/authorize?response_type=code&client_id=ipd-plm-gpcm&redirect_uri=" + quote(ru, safe="")
    r2 = c.get(url)
    loc = r2.headers.get("location","")
    print("[authz@evil] %d\nLOC=%s" % (r2.status_code, loc[:700]))
    print("="*66)
    # 3. 正常 redirect_uri 的完整 location（对照组）
    ru2 = "https://ogpcm.myoas.com/OPPOAccount/OauthCallBack"
    url2 = "https://sso.myoas.com/siam/oauth2.0/authorize?response_type=code&client_id=ipd-plm-gpcm&redirect_uri=" + quote(ru2, safe="")
    r3 = c.get(url2)
    print("[authz-normal] %d\nLOC=%s" % (r3.status_code, r3.headers.get("location","")[:700]))
    print("="*66)
    # 4. service 参数 open redirect：login?service= 是否直接跳到外部（CAS 经典漏洞）
    for svc in ["https://evil.example.com/steal", "https://sso.myoas.com/siam/oauth2.0/callbackAuthorize"]:
        rr = c.get("https://sso.myoas.com/siam/login?service=" + quote(svc, safe=""))
        print("[login service=%s] %d loc=%s len=%d" % (svc[:40], rr.status_code, rr.headers.get("location","")[:80], len(rr.content)))
        # 看 login 页面表单 action 是否保留 service
        m = re.search(r'<form[^>]*action="([^"]+)"', rr.text)
        if m: print("   form action:", m.group(1)[:200])
    print("="*66)
    # 5. TLS 证书
    import socket, ssl
    import cryptography.x509 as x509
    for h in ["sso.myoas.com","tms.myoas.com","ogpcm.myoas.com"]:
        try:
            ip = socket.getaddrinfo(h, 443, proto=socket.IPPROTO_TCP)[0][4][0]
            ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
            with ctx.wrap_socket(socket.socket(), server_hostname=h) as s:
                s.settimeout(8); s.connect((ip,443))
                cert = s.getpeercert(binary_form=True)
                c = x509.load_der_x509_certificate(cert)
                cn = c.subject.rfc4514_string()
                try:
                    ext = c.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
                    sans = [v.value for v in ext]
                except Exception:
                    sans = "?"
            print("[tls] %s -> %s | CN=%s | SAN=%s" % (h, ip, cn, ", ".join(sans)[:220]))
        except Exception as e:
            print("[tls] %s ERR %s: %s" % (h, type(e).__name__, e))