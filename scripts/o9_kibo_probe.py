# -*- coding: utf-8 -*-
"""crt.sh 重试(不同 query) + opwz.cn DNS + o9-ontest 登录页细节"""
import httpx, sys, json, socket, re, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def crtsh_v2(domain):
    """先 ?q=<domain> 拿 HTML 表格，再 %28 通配 JSON；失败重试"""
    for q in [("https://crt.sh/?q=" + domain + "&output=json", "plain"),
              ("https://crt.sh/?q=%25." + domain + "&output=json", "wild")]:
        for attempt in range(2):
            try:
                r = httpx.get(q[0], timeout=40, verify=False, headers={"User-Agent":"Mozilla/5.0 (Windows NT 10.0) Chrome/125"})
                ct = r.headers.get("content-type","")
                if r.status_code == 200 and r.text.strip().startswith("["):
                    out = set()
                    for e in r.json():
                        for n in (e.get("name_value","") or "").split("\n"):
                            n = n.strip().lstrip("*.").lower()
                            if n.endswith(domain) and "*" not in n: out.add(n)
                    return out
                else:
                    print("  [crt %s] status=%d ct=%s len=%d first=%s" % (q[1], r.status_code, ct[:30], len(r.text), r.text[:60].replace("\n"," ")))
            except Exception as e:
                print("  [crt %s] ERR %s" % (q[1], len(str(e))))
            time.sleep(3)
    return set()

print("### crt.sh myoas.com retry")
ns = crtsh_v2("myoas.com")
print("unique:", len(ns))
for n in sorted(ns): print(" ", n)

print("\n### DNS 解析检查")
for h in ["opwz.cn","www.opwz.cn","o9-ontest.chehejia.com","preprod.chehejia.com","prod.chehejia.com","coop.logwirecloud.com"]:
    try:
        ips = socket.getaddrinfo(h, 443, proto=socket.IPPROTO_TCP)
        print(" %-28s -> %s" % (h, ips[0][4][0]))
    except Exception as e:
        print(" %-28s ERR %s" % (h, type(e).__name__))

print("\n### o9-ontest /kibo2/Account/Login 页面")
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0"}
with httpx.Client(verify=False, follow_redirects=True, timeout=15, trust_env=False, headers=HEAD) as c:
    r = c.get("https://o9-ontest.chehejia.com/kibo2/Account/Login")
    print("final=%d url=%s len=%d" % (r.status_code, r.url, len(r.content)))
    txt = r.text
    m = re.search(rb'<title[^>]*>(.*?)</title>', r.content, re.I|re.S)
    if m: print("TITLE:", m.group(1).decode('utf-8','replace')[:80])
    # 表单字段
    for kw in ("name=\"", "input", "form", "csrf", "password", "hidden"):
        i = txt.find(kw)
        if i >= 0:
            print("KW[%s]: %s" % (kw, txt[max(0,i-50):i+120].replace("\n"," ")[:170]))
            break
    # 提取所有 input
    inputs = re.findall(r'<input[^>]*>', txt)[:20]
    for x in inputs:
        print(" INPUT:", x[:140])
    # script 引用
    for m2 in re.findall(r'<script[^>]*src="([^"]+)"', txt)[:10]:
        print(" SRC:", m2[:120])
    # 可能版本特征
    for kw2 in ("kibo","version","powered","copyright","iot.novell","landmark"):
        i = txt.lower().find(kw2)
        if i>=0: print("VER[%s]: %s" % (kw2, txt[max(0,i-30):i+100].replace("\n"," ")[:130]))