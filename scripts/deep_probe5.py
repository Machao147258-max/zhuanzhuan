# -*- coding: utf-8 -*-
"""itom/isp 内部系统页面与 API 端点提取"""
import httpx, sys, re, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}

with httpx.Client(verify=False, follow_redirects=True, timeout=15, trust_env=False, headers=HEAD) as c:
    for host in ["itom.myoas.com", "isp.myoas.com"]:
        print("\n### %s" % host)
        try:
            r = c.get("https://"+host+"/")
            print("status=%d len=%d ct=%s" % (r.status_code, len(r.content), r.headers.get("content-type","")[:30]))
            txt = r.text
            # 页面主体（去 HTML 标签）
            body = re.sub(r'<[^>]+>', ' ', txt)
            body = re.sub(r'\s+', ' ', body).strip()
            print("BODY:", body[:400])
            # script src
            srcs = re.findall(r'<script[^>]*src="([^"]+)"', txt)
            print("SCRIPTS:", srcs[:8])
            # API 路径
            apis = set(re.findall(r'["\'](/[a-zA-Z][a-zA-Z0-9_\-/]{3,60})["\']', txt))
            # 过滤静态
            apis = {a for a in apis if not a.endswith(('.js','.css','.png','.ico','.svg','.gif')) and 'static' not in a}
            print("PATHS:", sorted(apis)[:30])
            # 下载脚本找 api
            for s in srcs[:6]:
                url = s if s.startswith("http") else "https://"+host+s
                try:
                    jr = c.get(url, timeout=10)
                    if jr.status_code == 200 and len(jr.text) < 2_000_000:
                        t = jr.text
                        hits = set(re.findall(r'["\'](/[a-zA-Z0-9_\-/]{2,80}(?:/v\d+)?[a-zA-Z0-9_\-/]{1,60})["\']', t))
                        hits = {h for h in hits if not h.endswith(('.js','.css','.png','.svg')) and 'node_modules' not in h}
                        if hits:
                            print("  JS[%s] api hits: %s" % (s.split("/")[-1][:40], sorted(hits)[:25]))
                except Exception:
                    pass
        except Exception as e:
            print("ERR", type(e).__name__, str(e)[:100])