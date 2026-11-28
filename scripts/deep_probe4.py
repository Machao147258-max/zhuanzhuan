# -*- coding: utf-8 -*-
"""mtp SPA JS 提取 + mindgpt 403 判定 + api-boss-public msg 原始字节"""
import httpx, sys, re, json, base64
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}

with httpx.Client(verify=False, follow_redirects=True, timeout=15, trust_env=False, headers=HEAD) as c:
    print("### mtp SPA JS 资源")
    r = c.get("https://mtp.myoas.com/oppo-mobile-platform/")
    srcs = re.findall(r'<script[^>]*src="([^"]+)"', r.text)
    css = re.findall(r'<link[^>]*href="([^"]+\.css[^"]*)"', r.text)
    print("scripts:", srcs)
    print("css:", css[:5])
    # 下载全部 js（含主包），找 api 端点
    api_hits = set()
    for s in srcs:
        url = s if s.startswith("http") else "https://mtp.myoas.com/oppo-mobile-platform/" + s.lstrip("/")
        try:
            jr = c.get(url)
            if jr.status_code == 200:
                txt = jr.text
                print("  [%s] len=%d" % (s.split("/")[-1][:50], len(txt)))
                # 提取 URL/API 端点
                for m in re.findall(r'["\'](/[a-zA-Z0-9_\-/]{4,80}(?:/v\d+)?/[a-zA-Z0-9_\-/]{2,80})["\']', txt):
                    if "static" not in m and ".js" not in m and ".css" not in m:
                        api_hits.add(m)
            else:
                print("  [%s] status=%d" % (s.split("/")[-1][:50], jr.status_code))
        except Exception as e:
            print("  [%s] ERR %s" % (s.split("/")[-1][:50], type(e).__name__))
    print("API hits (%d):" % len(api_hits))
    for a in sorted(api_hits)[:60]:
        print("   ", a)

    print("\n### mindgpt 403 判定（对比 WAF/网关特征）")
    r = c.get("https://mindgpt.chehejia.com/actuator")
    print("status=%d len=%d server=%s" % (r.status_code, len(r.content), r.headers.get("server","")))
    b = r.content[:300]
    print("body head:", b)
    # 判断 securityfs/oppo WAF 特征
    print("has 'securityfs':", b"securityfs" in r.content, "| has '412':", b"412" in r.content)
    m = re.search(rb'(<title[^>]*>.*?</title>)', r.content, re.I|re.S)
    if m: print("title:", m.group(1).decode('utf-8','replace'))
    print("headers:", dict(r.headers))

    print("\n### api-boss-public /api msg 原始 hex")
    r = c.post("https://api-boss-public.chehejia.com/api", content=b"{}", headers={"Content-Type":"application/json"})
    b = r.content
    print("len=%d hex=%s" % (len(b), b[:120].hex()))
    try:
        j = r.json()
        print("json:", j)
    except Exception:
        print("not json:", b[:200])