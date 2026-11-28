# -*- coding: utf-8 -*-
"""验证 S3 桶 baymax-go-static-front 是否公开可读/可列举"""
import httpx, sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HEAD = {"User-Agent": "Mozilla/5.0"}

urls = [
 "https://baymax-go-static-front.s3.amazonaws.com/",
 "https://baymax-go-static-front.s3.amazonaws.com/?list-type=2",
 "https://s3.amazonaws.com/baymax-go-static-front/",
 "https://baymax-go-static-front.s3.cn-north-1.amazonaws.com.cn/",
 "https://baymax-go-static-front.s3.ap-southeast-1.amazonaws.com/",
 "https://baymax-go-static-front.s3.us-east-1.amazonaws.com/?list-type=2",
 # 已知 key 直接试读
 "https://baymax-go-static-front.s3.amazonaws.com/packages/baymax-go-static-front/prod/itsm-front-dosm-web/prod-incremental-static-deploy/release/douc/api/v1/ss o/source/proxy.html",
 "https://itsm.myoas.com/packages/baymax-go-static-front/",
]

with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    for u in urls:
        try:
            r = c.get(u)
            ct = r.headers.get("content-type","")[:30]
            body = r.text[:220].replace("\n"," ")
            tag = ""
            if r.status_code == 200 and "<ListBucketResult" in r.text:
                tag = " <<< LISTABLE"
            if "<Code>" in r.text:
                m = re.search(r'<Code>([^<]+)</Code>', r.text)
                tag = " <- s3err:%s" % (m.group(1) if m else "?")
            print("[%d] %-85s ct=%-28s %s" % (r.status_code, u, ct, body[:150]+tag))
        except Exception as e:
            print("ERR %-85s %s" % (u, type(e).__name__))

print("\n### itsm 前端资源路径（对照 S3 key 前缀）")
with httpx.Client(verify=False, follow_redirects=False, timeout=12, trust_env=False, headers=HEAD) as c:
    r = c.get("https://itsm.myoas.com/")
    for m in re.findall(r'(?:src|href)="([^"]+)"', r.text):
        print("  ", m[:100])
    r2 = c.get("https://itsm.myoas.com/douc/api/v1/ss o/source/proxy.html", follow_redirects=False)
    print("proxy.html direct: %d ct=%s" % (r2.status_code, r2.headers.get("content-type","")[:30]))