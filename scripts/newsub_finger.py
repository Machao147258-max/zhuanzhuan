# -*- coding: utf-8 -*-
"""新增子域批量指纹：myoas + chehejia 新发现域"""
import httpx, sys, re, json, concurrent.futures as cf
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0",
        "Accept-Language": "zh-CN,zh;q=0.9"}

targets = [
 "open-apimarket-sandbox.myoas.com","paa-websocket.myoas.com","sbc-eu.myoas.com","sbc-sg.myoas.com",
 "ccp-ip.myoas.com","ccp-oi.myoas.com","ccp-ws.myoas.com","gbaas-file-mwps.myoas.com","gbaas-file-mwps-sgp.myoas.com",
 "shimo-test.myoas.com","oray.myoas.com","epush.myoas.com","mo.myoas.com","imworkbench.myoas.com",
 "cem-survey.myoas.com","dm-g-dts-api.myoas.com","dm-g-dts-api-test.myoas.com","localhost-mtp.myoas.com",
 "isp.myoas.com","itom.myoas.com","odocs-ocs.myoas.com","static-ccp.myoas.com","gcsm-ws-in.myoas.com",
 "mindgpt.chehejia.com","authenticate.chehejia.com","api-boss-public.chehejia.com","likey-open.chehejia.com",
 "likey-open-ontest.chehejia.com","gpw13.myoas.com","gpw14.myoas.com","obx.myoas.com","mtp.myoas.com",
]

def probe(host):
    try:
        with httpx.Client(verify=False, follow_redirects=False, timeout=8, trust_env=False, headers=HEAD) as c:
            r = c.get("https://"+host+"/")
            loc = r.headers.get("location","")
            t = ""
            m = re.search(rb'<title[^>]*>(.*?)</title>', r.content, re.I|re.S)
            if m: t = m.group(1).decode('utf-8','replace').strip()[:60]
            srv = r.headers.get("server","")
            sc = r.headers.get("set-cookie","")[:50]
            return (host, r.status_code, loc[:80], t, srv, sc, len(r.content))
    except Exception as e:
        return (host, "ERR", type(e).__name__, "", "", "", 0)

res = []
with cf.ThreadPoolExecutor(max_workers=10) as ex:
    for r in ex.map(probe, targets):
        res.append(r)

for (h, st, loc, t, srv, sc, ln) in sorted(res, key=lambda x: x[0]):
    if st == "ERR":
        print("[%-38s] ERR %s" % (h, loc))
    else:
        print("[%-38s] %-3s loc=%-60s title=%-28s srv=%s cookie=%s len=%d" % (h, st, loc, t, srv, sc, ln))
json.dump(res, open("newsub_finger.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)