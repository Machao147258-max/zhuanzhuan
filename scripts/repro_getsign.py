#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""libsignLib.so getSign 算法离线复现（PoC）
实证链（capstone Thumb 反汇编 + PLT 符号映射 + .data 字符串）：
  out[i] = X[(2i) % lenX] ^ Y[(2i+1) % lenY]   (X=toBytes(data), Y=toBytes(devID))
  sb = out || "smiletozz"   (0x14F60)
  sign = md5hex(sb)  -> 32 位小写 hex

输入参数与 APK 运行时 getSign(String data, Context) 对齐。
devID 样本：抓包 Cookie tk=A72EA6A41335D529078A7A2EBF342AD6 (lego-devid)。
"""
import hashlib

SMILE_TRAIL = b"smiletozz"   # @0x14F60，9 字节
HARD_SHA1 = "57245B122E927B9DDD4B01CD67B9202B96C3ABED"  # @0x14B40

def to_bytes(data: bytes) -> bytes:
    """对应 _Z7toBytes: jstring -> UTF-8/ASCII 字节，直接取原始字节"""
    return bytes(data)

def get_sign(data: bytes, dev_id: str) -> str:
    X = to_bytes(data)
    Y = to_bytes(dev_id.encode('utf-8'))
    lenX, lenY = len(X), len(Y)
    if lenX == 0 or lenY == 0:
        raise ValueError("empty input")
    out = bytearray(lenX)
    for i in range(lenX):
        out[i] = X[(2 * i) % lenX] ^ Y[(2 * i + 1) % lenY]
    sb = bytes(out) + SMILE_TRAIL
    return hashlib.md5(sb).hexdigest()

if __name__ == "__main__":
    # 验证 1：确定性+可复现（同一输入两次一致）
    data = b"{\"businessUnitId\":\"m_wap_web\",\"scenes\":5,\"page\":1}"
    dev = "A72EA6A41335D529078A7A2EBF342AD6"
    s1 = get_sign(data, dev)
    s2 = get_sign(data, dev)
    print("sign(data1) :", s1)
    print("deterministic:", s1 == s2)

    # 验证 2：X 与 Y 变化都会改变输出（算法对输入敏感）
    s3 = get_sign(data, dev.lower())
    s4 = get_sign(data, dev + "x")
    print("different dev(lower) :", s3)
    print("different dev(+x)    :", s4)
    print("s1!=s3:", s1 != s3, " s1!=s4:", s1 != s4)

    # 验证 3：lenX=1 边界（2i%1=0, (2i+1)%lenY 递增）
    print("lenX=1:", get_sign(b"A", dev))
    # 验证 4：全 0 输入 → out 全 = Y[奇%lenY]
    print("nulls  :", get_sign(b"\x00" * 8, dev))
    print("SMILETRAIL:", SMILE_TRAIL, "len:", len(SMILE_TRAIL))
    print("HARD_SHA1 :", HARD_SHA1, "len:", len(HARD_SHA1))