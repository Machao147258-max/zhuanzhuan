# -*- coding: utf-8 -*-
"""libsignLib.so::getSign 纯 Python 复现（与 Qiling/unidbg 拟真结果对拍）

native 反汇编（Thumb, 0x8224-0x8290）结论：
    X[i] = in[(2*i) % lenIn] ^ dev[(2*i+1) % lenDev]     i = 0..lenIn-1
    sign = MD5( X || b"smiletozz" ).hexdigest()          # 32 hex 小写
其中 in = Java 侧 sortParams 后传入的已 URLEncode 字符串（UTF-8 字节），
     dev = SignUtil.getDeviceId() 返回的设备号字符串（UTF-8 字节）。
"""
import hashlib

SALT = b"smiletozz"


def zz_sign(params_str: str, device_id: str, salt: bytes = SALT) -> str:
    data = params_str.encode("utf-8")
    dev = device_id.encode("utf-8")
    if not data or not dev:
        return ""
    n = len(data)
    x = bytes(data[(2 * i) % n] ^ dev[(2 * i + 1) % len(dev)] for i in range(n))
    return hashlib.md5(x + salt).hexdigest()


if __name__ == "__main__":
    CASES = [
        ("a=1&b=2", "testdeviceid0123456789", "001f7714f7c833144c4f00f5d8c200ff"),
        ("foo=bar&baz=qux", "testdeviceid0123456789", "ed45e83b25e15e703298832edb6b0b9e"),
        ("x=1&y=2&z=3&k=v", "abcdef012345", "2865a478cb2ddfcb64c4bf8ed89587c1"),
    ]
    ok = 0
    for p, d, want in CASES:
        got = zz_sign(p, d)
        hit = got == want
        ok += hit
        print("%-18r %-24r %s %s" % (p, d, got, "MATCH" if hit else "MISMATCH want " + want))
    print("result: %d/%d" % (ok, len(CASES)))
