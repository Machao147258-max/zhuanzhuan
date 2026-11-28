# -*- coding: utf-8 -*-
"""fingerprint_probe.py — 52 资产批量指纹探测 (L1 观察层)
输出: DNS解析IP / HTTP状态 / Server / 标题 / 重定向 / Set-Cookie / body大小 / TLS证书CN
"""
import socket, ssl, json, concurrent.futures as cf
import httpx

TARGETS = [
    "www.heytap.com","crm.oppo.com","pay-ou.myoas.com","upm.myoas.com","odocs.myoas.com",
    "operation-eu.myoas.com","learning.lixiang.com","esign.myoas.com","supplier-dev.lixiang.com",
    "e.heytap.com","ipd-s.myoas.com","tech.heytap.com","itom.myoas.com","lock.oppo.com",
    "adfs.t2mail.myoas.com","o9-ontest.chehejia.com","mall.myoas.com","sbox.myoas.com",
    "www.opposhop.cn","isp.myoas.com","gcsm-eu.myoas.com","st.heytap.com","bshop.oppo.com",
    "zhongbao.heytap.com","ofans.oppo.cn","api.lixiang.com","finance.heytap.com",
    "translate-patent.myoas.com","msec.opposhop.cn","muc.heytap.com","openapi.wanyol.com",
    "code.oppo.com","mail1.t2mail.myoas.com","tms.myoas.com","connect.oppo.com",
    "lianshan.xyz","design.heytap.com","hr.myoas.com","factory-eu.myoas.com",
    "danghuan.heytap.com","gkm-portal.oppo.com","ttoolv-ou.myoas.com","brand.heytap.com",
    "desai-dev.internal.lianshan.xyz","lianshan.lixiang.com","fengj.com","ogpcm.myoas.com",
    "credit.heytap.com","pay.heytap.com","id.lixiang.com",
]

def dns_a(host):
    try:
        return socket.gethostbyname(host)
    except Exception as e:
        return "ERR:%s" % e

def tls_cn(host, port=443, timeout=6):
    """极速 TLS 握手取证书 CN"""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            with ctx.wrap_socket(s, server_hostname=host) as ss:
                cert = ss.getpeercert()
                if not cert:
                    # 拿 DER 转 subject 简览
                    der = ss.getpeercert(binary_form=True)
                    return "cn=n/a(der:%d)" % len(der) if der else "cn=EMPTY"
                subj = dict(x[0] for x in cert.get('subject', ()))
                san = cert.get('subjectAltName', ())
                return "cn=%s san=%s" % (subj.get('commonName', '?'), ','.join(v for _, v in san[:3]))
    except Exception as e:
        return "TLS_ERR:%s" % type(e).__name__

def http_probe(host):
    rec = {"host": host}
    rec["ip"] = dns_a(host)
    rec["tls"] = tls_cn(host)
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36",
               "Accept-Language": "zh-CN,zh;q=0.9"}
    try:
        with httpx.Client(verify=False, follow_redirects=False, timeout=10, http2=False, headers=headers,
                          trust_env=False) as c:
            r = c.get("https://%s/" % host)
            rec["status"] = r.status_code
            rec["server"] = r.headers.get("server", "")
            rec["powered"] = r.headers.get("x-powered-by", "")
            rec["setcookie"] = (r.headers.get("set-cookie", "") or "")[:80]
            rec["ct"] = r.headers.get("content-type", "")[:50]
            rec["loc"] = r.headers.get("location", "")
            rec["len"] = len(r.content)
            # 标题
            import re
            m = re.search(rb'<title[^>]*>(.*?)</title>', r.content, re.I | re.S)
            rec["title"] = m.group(1).decode('utf-8', 'replace').strip()[:100] if m else ""
    except Exception as e:
        rec["status"] = "ERR:%s" % type(e).__name__
        rec["server"] = str(e)[:80]
    return rec

def main():
    out = []
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(http_probe, h): h for h in TARGETS}
        for f in cf.as_completed(futs):
            out.append(f.result())
    out.sort(key=lambda r: r["host"])
    with open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\fingerprint_result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    # stdout 摘要表
    print("%-32s %-16s %-5s %-22s %-46s %s" % ("HOST", "IP", "ST", "TLS/CN", "TITLE", "LOC/COOK"))
    for r in out:
        print("%-32s %-16s %-5s %-22s %-46s %s" % (
            r["host"], r["ip"][:15], str(r["status"])[:5], r["tls"][:22],
            r.get("title", "")[:46], (r.get("loc") or r.get("setcookie", ""))[:40]))
    print("total=%d" % len(out))

if __name__ == "__main__":
    main()