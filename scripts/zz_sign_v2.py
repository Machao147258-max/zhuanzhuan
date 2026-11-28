#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""转转 12.13.0 请求签名算法 —— 纯 Python 端到端复现 (zz_sign_v2)。

完整调用链还原 (基于 libsignLib.so 静态反汇编 + jadx SignUtil.java + dex 字节码):

Java 侧 SignUtil.getSign(Map<String,String> map):
    sortParams = getSortParams(map)
        keys = sorted(map.keySet())               # Collections.sort(ArrayList) 字典序
        sb = "".join(k + "=" + map[k] for k in keys if k is not None and k != "")
        sortParams = URLEncoder.encode(sb, "UTF-8")  # 无分隔符连接后整体编码
    sign = native_getSign(sortParams, context)    # context = i.p0.d.y1.b0.a

native getSign(str, ctx):
    1. sha1 = get_app_sign_sha1(ctx)   # PackageManager 签名 -> X.509 -> SHA1 -> BigInteger %032x hex
    2. if sha1 != "57245B122E927B9DDD4B01CD67B9202B96C3ABED": return NULL   # 签名门禁
    3. devID = getDevID()              # JNI 调 Java SignUtil.getDeviceId() = w.b() = DeviceUtil.getDeviceId()
    4. first = utf8(str); second = utf8(devID)
       stream[i] = first[(2*i) % len(first)] ^ second[(2*i+1) % len(second)]  for i in range(len(first))
    5. out = stream + b"smiletozz" (9B)
    6. return MD5(out) hexdigest (toHex(getDigestedBytes(out)), %032x 小写)

验证:
    APK com.wuba.zhuanzhuan_12.13.0.apk 签名证书链 cert[2] SHA1 = 57245B122E927B9DDD4B01CD67B9202B96C3ABED
    == rodata 0x14B40 门禁常量 (app_sing_str 初值)  -> 门禁即校验真实 APK 签名
"""
import hashlib
from urllib.parse import quote_plus

SALT = b"smiletozz"
GATE_SIGN_SHA1 = "57245B122E927B9DDD4B01CD67B9202B96C3ABED"  # 若 APP 签名 SHA1 非此值 native 返回 NULL


# ---------- Java 侧 SignUtil.getSortParams ----------
def get_sort_params(params: dict) -> str:
    """模拟 SignUtil.getSortParams: 排序 key -> key=value 无分隔拼接 -> URLEncoder(UTF-8)。"""
    if not params:
        return ""
    sb = ""
    for k in sorted(params.keys()):          # Collections.sort 字典序
        if k:                                # TextUtils.isEmpty 过滤
            v = params.get(k)
            sb += k + "=" + ("" if v is None else str(v))
    # Java URLEncoder.encode(s, "UTF-8"): 字母数字与 . - * _ 保留, 空格->+, 其余 %XX
    return quote_plus(sb, safe="-_.*")


# ---------- native getSign (libsignLib.so) ----------
def make_stream(payload: bytes, device_id: bytes) -> bytes:
    n, m = len(payload), len(device_id)
    if n == 0 or m == 0:
        raise ValueError("payload/deviceId 不能为空")
    return bytes(payload[(2 * i) % n] ^ device_id[(2 * i + 1) % m] for i in range(n))


def native_get_sign(payload: str, device_id: str) -> str:
    data = payload.encode("utf-8")
    did = device_id.encode("utf-8")
    stream = make_stream(data, did)
    digest = hashlib.md5(stream + SALT).digest()
    return "%032x" % int.from_bytes(digest, "big")


def get_sign(params: dict, device_id: str) -> tuple:
    """端到端: SignUtil.getSign 全链路 -> (sign, sortParams)。"""
    sp = get_sort_params(params)
    if not sp:
        return ("", "")
    sign = native_get_sign(sp, device_id)
    return (sign, sp)


def main():
    # 已知真值 (unidbg 轨迹对拍) —— 针对 native 层输入 (getSortParams 之后/编码前原始串)
    cases = [
        ("a=1&b=2", "testdeviceid0123456789", "001f7714f7c833144c4f00f5d8c200ff"),
        ("foo=bar&baz=qux", "testdeviceid0123456789", "ed45e83b25e15e703298832edb6b0b9e"),
    ]
    ok = True
    for payload, dev, expect in cases:
        sign = native_get_sign(payload, dev)
        print("[%s] payload=%-16s dev=%-24s -> %s" % ("OK " if sign == expect else "MISMATCH", payload, dev, sign))
        if sign != expect:
            print("        expect:", expect)
            ok = False

    # 端到端演示: SignUtil.getSign(map) = native(getSortParams(map), ctx)
    params = {"abValue": "", "pageNo": "1", "from": "", "sessionData": "{\"sessionId\":\"V1008250211aB3c\"}"}
    sign, sp = get_sign(params, "testdeviceid0123456789")
    print("\n[chain] SignUtil.getSign demo:")
    print("  getSortParams =", sp)
    print("  sign          =", sign)

    # URLEncoder 行为演示 (空格 / 中文)
    sp2 = get_sort_params({"q": "hello world", "u": "张三", "t": "1"})
    print("\n[enc] getSortParams({'q':'hello world','u':'张三','t':'1'}) =", sp2)
    print("      URLEncoder 验证: 空格->+, 中文->UTF-8 %XX")
    print("\n[=] all matched:", ok)


if __name__ == "__main__":
    main()