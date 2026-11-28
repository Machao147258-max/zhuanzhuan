# -*- coding: utf-8 -*-
"""content.360pay.cn 第三套签名体系（secure_paras DES 整包）动态验证"""
import hashlib, time, base64, urllib.request, urllib.parse
from pyDes import des, CBC, PAD_PKCS5  # pip install pyDes

# 密钥表（源码 O000000o.java）
SIGN_KEYS = {"credit":"FAD54773","debit":"D105DBE4","3":"0EED04A2","4":"271800C1","5":"37B54904","7":"63965BED"}
DES_KEYS  = {"credit":"073312dd2a8481f4","debit":"5a1de17377f02467","3":"3a589f21c30d09ca","4":"a099529dd124a2b2","5":"e503e70361f1c0ba","7":"b104cdcec20bce8b"}

def md5(s): return hashlib.md5(s.encode("utf-8")).hexdigest()

def build_secure_paras(params, appid):
    """复刻 O000OO0o.O000000o(O0000o)：排序拼接 -> &sign=MD5(串+signKey) -> DES-CBC(base64)"""
    ts = str(int(time.time()*1000))
    params = dict(params); params["ts"] = ts
    items = sorted(params.items())
    sb = "&".join("%s=%s"%(k,v) for k,v in items if v not in (None,""))
    sign = md5(sb + SIGN_KEYS[appid])
    full = sb + "&sign=" + sign
    deskey = bytes.fromhex(DES_KEYS[appid])
    k = des(deskey, CBC, deskey, pad=None, padmode=PAD_PKCS5)
    return base64.b64encode(k.encrypt(full.encode())).decode()

def post(u, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(u, data=body, method="POST")
    req.add_header("Content-Type","application/x-www-form-urlencoded")
    req.add_header("User-Agent","Mozilla/5.0 (Linux; Android 11) 360GameHall/1.0")
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return r.status, r.read().decode("utf-8","replace")
    except urllib.error.HTTPError as e: return e.code, e.read().decode("utf-8","replace")
    except Exception as e: return "ERR", str(e)
def show(tag,s,t): print("== %s -> HTTP %s"%(tag,s)); print(t[:260].replace("\n"," ")); print()

# 1) 基线：无 secure_paras（对比之前 1001）
show("1 mobileFlow/query 无secure_paras", *post("https://content.360pay.cn/mobileFlow/query", {"page":"1"}))
# 2) credit appid + 伪造 secure_paras
sp = build_secure_paras({"page":"1","page_size":"10"}, "credit")
show("2 mobileFlow/query credit+secure_paras", *post("https://content.360pay.cn/mobileFlow/query", {"secure_paras": sp}))
# 3) debit appid + 伪造 secure_paras
sp = build_secure_paras({"page":"1"}, "debit")
show("3 mobileFlow/query debit+secure_paras", *post("https://content.360pay.cn/mobileFlow/query", {"secure_paras": sp}))
# 4) FuelCard/index credit（配置面端点，之前 GET 空参 0000）
sp = build_secure_paras({"type":"1"}, "credit")
show("4 FuelCard/index credit+secure_paras", *post("https://content.360pay.cn/FuelCard/index", {"secure_paras": sp}))
# 5) 对照：随机 secure_paras（DES 解不开）
show("5 mobileFlow/query 随机secure_paras", *post("https://content.360pay.cn/mobileFlow/query", {"secure_paras":"x"*20}))
