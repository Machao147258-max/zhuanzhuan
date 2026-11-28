# -*- coding: utf-8 -*-
"""请求 /zz/transfer/getsearchword，打印全部响应头，检查 zztk 令牌下发。"""
import http.client, ssl, sys, time
sys.stdout.reconfigure(encoding='utf-8')

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

conn = http.client.HTTPSConnection("app.zhuanzhuan.com", 443, timeout=15, context=ctx)

body = "abValue=&pageNo=1&from=&sessionData=" + "{\"sessionId\":\"V1008250211aB3c\"}".replace("\"", "%22")
headers = {
    "Content-Type": "application/x-www-form-urlencoded",
    "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 15; SDY-AN00 Build/HUAWEISDY-AN00)",
    "Cookie": "id58=fUZAK2rcg/+3/jacTbiLAg==",
}
conn.request("POST", "/zz/transfer/getsearchword", body=body.encode("utf-8"), headers=headers)
r = conn.getresponse()
data = r.read()
print("STATUS:", r.status)
print("=== RESPONSE HEADERS ===")
for k, v in r.getheaders():
    print(f"{k}: {v}")
print("=== BODY ===")
print(data.decode("utf-8", "replace")[:500])