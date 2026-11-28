# -*- coding: utf-8 -*-
"""assets/com.wuba.zhuanzhuan.cert.pem 为 base64(XOR(明文,0xFF)) -> 还原并解析证书"""
import base64, re, hashlib

SRC = r'F:\apk逆向,测试\转转\_analysis\apk\assets\com.wuba.zhuanzhuan.cert.pem'
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\asset_plain.pem'

raw = open(SRC, 'rb').read()
pad = b'=' * (-len(raw) % 4)
dec = base64.b64decode(raw + pad)
plain = bytes(b ^ 0xFF for b in dec)
open(OUT, 'wb').write(plain)
print("plain len", len(plain))
print(plain[:80])
print("...")

blocks = re.findall(rb'-----BEGIN ([A-Z ]+)-----([A-Za-z0-9+/=\s]+?)-----END \1-----', plain, re.S)
print("blocks:", len(blocks))
try:
    from cryptography import x509
    from cryptography.hazmat.backends import default_backend
    for typ, b64 in blocks:
        der = base64.b64decode(re.sub(rb'\s', b'', b64))
        print("== %s der=%d sha256=%s sha1=%s" % (typ.decode(), len(der),
              hashlib.sha256(der).hexdigest(), hashlib.sha1(der).hexdigest()))
        if typ == b'CERTIFICATE':
            c = x509.load_der_x509_certificate(der, default_backend())
            print("   subject :", c.subject.rfc4514_string())
            print("   issuer  :", c.issuer.rfc4514_string())
            print("   validity:", c.not_valid_before_utc, "->", c.not_valid_after_utc)
            print("   selfsign:", c.subject == c.issuer, "| alg", c.signature_algorithm_oid._name)
            try:
                bc = c.extensions.get_extension_for_class(x509.BasicConstraints).value
                print("   basicConstraints CA=%s pathlen=%s" % (bc.ca, bc.path_length))
            except Exception:
                print("   no basicConstraints")
            try:
                san = c.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
                print("   SAN:", san.get_values_for_type(x509.DNSName))
            except Exception:
                pass
except ImportError as ex:
    print("no cryptography:", ex)
