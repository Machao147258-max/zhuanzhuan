# -*- coding: utf-8 -*-
"""probe_new_domains.py — 证书 SAN 暴露的同源域可达性验证"""
import socket, ssl, json
import httpx

NEW_DOMAINS = [
    "heytapcs.com", "heytap.cn", "opay.heytapmobi.com",
    "opdwz.cn", "coloros.net", "coloros.com", "nearme.com.cn",
    "finshell-cib.com", "h5-finshell.com", "finzjr.com",
    "o9-preprod.chehejia.com", "o9-prod.chehejia.com",
    "pay-overseas-test.wanyol.com", "finance-test.wanyol.com",
    "www.wanyol.com", "wanyol.com",
]

def probe(host):
    rec = {"host": host}
    try:
        rec["ip"] = socket.gethostbyname(host)
    except Exception as e:
        rec["ip"] = "NXDOMAIN"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}
    try:
        with httpx.Client(verify=False, follow_redirects=False, timeout=8, trust_env=False, headers=headers) as c:
            r = c.get("https://%s/" % host)
            rec["status"] = r.status_code
            rec["server"] = r.headers.get("server", "")
            rec["loc"] = r.headers.get("location", "")
            rec["len"] = len(r.content)
            import re
            m = re.search(rb'<title[^>]*>(.*?)</title>', r.content, re.I | re.S)
            rec["title"] = m.group(1).decode('utf-8', 'replace').strip()[:60] if m else ""
    except Exception as e:
        rec["status"] = "ERR:%s" % type(e).__name__
    return rec

outs = []
for h in NEW_DOMAINS:
    outs.append(probe(h))
    # 若 https 失败再试 http
for r in outs:
    if str(r.get("status","")).startswith("ERR"):
        try:
            import httpx
            with httpx.Client(verify=False, follow_redirects=False, timeout=8, trust_env=False,
                              headers={"User-Agent":"Mozilla/5.0 Chrome/125.0"}) as c:
                rr = c.get("http://%s/" % r["host"])
                r["http_status"] = rr.status_code
                r["http_loc"] = rr.headers.get("location","")
        except Exception as e:
            r["http_status"] = "ERR:" + type(e).__name__
for r in outs:
    print("%-32s %-16s %-5s %-20s %s" % (r["host"], r["ip"], r.get("status",""), r.get("server","")[:20], (r.get("loc") or r.get("title",""))[:50]))
with open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\new_domains_result.json','w',encoding='utf-8') as f:
    json.dump(outs, f, ensure_ascii=False, indent=1)