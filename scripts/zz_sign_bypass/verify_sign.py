# -*- coding: utf-8 -*-
"""提取 APK 签名证书 SHA1，与 rodata 门禁常量 57245B122E927B9DDD4B01CD67B9202B96C3ABED 比对。"""
import sys, zipfile, hashlib
sys.stdout.reconfigure(encoding='utf-8')

APK = r"F:\apk逆向,测试\转转\com.wuba.zhuanzhuan_12.13.0.apk"
GATE = "57245B122E927B9DDD4B01CD67B9202B96C3ABED"

def parse_pkcs7_der_cert(der):
    """从 PKCS#7 SignedData 中提取签名者证书 (DER)。简化解析：找第一个 X.509 证书 TLV。"""
    # 粗解析: 在 der 中搜索 30 82 (SEQUENCE len2) 且内部含 06092a864886f70d010101 的证书
    # 更稳: 遍历找 '0\x82' + len 块, 检查 0xa0 0x03 0x02 0x01 或 OID sha256 等
    idx = 0
    found = []
    # SignedData 中 certificates 一般是 [0] IMPLICIT (0xa0) 包含多个 30 82 ... SEQUENCE
    # 简单法: 扫描所有 SEQUENCE, 检查其内容以 tbsCertificate 特征开始
    for m in range(len(der) - 4):
        if der[m] == 0x30 and der[m+1] == 0x82:
            ln = (der[m+2] << 8) | der[m+3]
            end = m + 4 + ln
            if end <= len(der) and ln > 100:
                body = der[m+4:end]
                # X.509 v3 cert: 版本可省略; 特征: 第3字节后是 serial, 且 body 内包含 06 09 2a 86 48 86 f7 0d 01 01 (rsaEncryption) 或 06 08 2a 86 48 ce 3d 04 03
                if b'\x06\x09\x2a\x86\x48\x86\xf7\x0d\x01\x01' in body or b'\x06\x08\x2a\x86\x48\xce\x3d\x04\x03' in body:
                    found.append((m, der[m:m+4+ln]))
    return found

def parse_cert_tbs(cert_der):
    """提取证书主体 TBS (排除签名算法/签名值)，用于 SHA1。其实 Signature.toByteArray() = 完整证书 DER，
       get_app_sign_sha1 是对完整证书 DER 做 SHA1。直接 SHA1 完整 DER。"""
    return cert_der

def extract_sigs(apk):
    with zipfile.ZipFile(apk) as z:
        names = [n for n in z.namelist() if n.startswith('META-INF/') and n.upper().endswith(('.RSA', '.DSA', '.EC'))]
        print("signature files:", names)
        for n in names:
            der = z.read(n)
            certs = parse_pkcs7_der_cert(der)
            print(f"  {n}: {len(certs)} cert blocks")
            for i, (off, c) in enumerate(certs):
                sha1 = hashlib.sha1(c).hexdigest().upper()
                print(f"    cert[{i}] len={len(c)} SHA1={sha1}  match_gate={sha1 == GATE}")

extract_sigs(APK)

# v2/v3 签名可能不在 META-INF; 若失败再补 apksigner 方式
print("\nGATE:", GATE)