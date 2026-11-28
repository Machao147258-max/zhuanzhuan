# -*- coding: utf-8 -*-
"""被动子域枚举：crt.sh for myoas.com + 目标探测 opwz.cn / o9-ontest"""
import httpx, sys, json, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def crtsh(domain):
    try:
        r = httpx.get("https://crt.sh/?q=%%%s&output=json" % domain, timeout=30, verify=False, headers={"User-Agent":"Mozilla/5.0"})
        names = set()
        for e in r.json():
            n = e.get("name_value","")
            for x in n.split("\n"):
                x = x.strip().lstrip("*.")
                if x and x.lower().endswith(domain):
                    names.add(x.lower())
        return names
    except Exception as ex:
        return ("ERR", type(ex).__name__, str(ex)[:120])

print("### crt.sh myoas.com")
names = crtsh("myoas.com")
if isinstance(names, tuple):
    print("ERR", names)
else:
    print("unique subdomains:", len(names))
    for n in sorted(names): print(" ", n)

print("\n### crt.sh chehejia.com")
names2 = crtsh("chehejia.com")
if isinstance(names2, tuple):
    print("ERR", names2)
else:
    print("unique:", len(names2))
    for n in sorted(names2): print(" ", n)

print("\n### opwz.cn 短链探测")
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}
with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    for p in ["", "/", "/s/abc", "/r/abc", "/api", "/api/short"]:
        try:
            r = c.get("https://opwz.cn"+p)
            print("[opwz %-8s] %d ct=%s loc=%s" % (p or "/", r.status_code, r.headers.get("content-type","")[:30], r.headers.get("location","")[:60]))
        except Exception as e:
            print("[opwz %-8s] ERR %s" % (p, type(e).__name__))

print("\n### o9-ontest.chehejia.com Kibo2")
with httpx.Client(verify=False, follow_redirects=True, timeout=15, trust_env=False, headers=HEAD) as c:
    for u in ["https://o9-ontest.chehejia.com/", "https://o9-ontest.chehejia.com/Kibo2",
              "https://preprod.chehejia.com/", "https://prod.chehejia.com/"]:
        try:
            r = c.get(u)
            t = ""
            import re as _re
            m = _re.search(rb'<title[^>]*>(.*?)</title>', r.content, _re.I|_re.S)
            if m: t = m.group(1).decode('utf-8','replace').strip()[:80]
            print("[%s] %d url=%s ct=%s TITLE=%s" % (u.split('//')[1][:34], r.status_code, r.url, r.headers.get("content-type","")[:25], t))
        except Exception as e:
            print("[%s] ERR %s" % (u, type(e).__name__))