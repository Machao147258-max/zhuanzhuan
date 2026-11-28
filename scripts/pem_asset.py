# -*- coding: utf-8 -*-
"""解析 assets/com.wuba.zhuanzhuan.cert.pem 与 .so 内嵌证书"""
import re, base64, hashlib

P = r'F:\apk逆向,测试\转转\_analysis\apk\assets\com.wuba.zhuanzhuan.cert.pem'
d = open(P, 'rb').read()
blocks = re.findall(rb'-----BEGIN ([A-Z ]+)-----([A-Za-z0-9+/=\s]+?)-----END \1-----', d)
print("blocks:", len(blocks))

try:
    from cryptography import x509
    from cryptography.hazmat.backends import default_backend
    for typ, b64 in blocks:
        der = base64.b64decode(re.sub(rb'\s', b'', b64))
        print("== type %s der=%d sha256=%s" % (typ.decode(), len(der), hashlib.sha256(der).hexdigest()))
        if typ == b'CERTIFICATE':
            c = x509.load_der_x509_certificate(der, default_backend())
            print("   subject:", c.subject.rfc4514_string())
            print("   issuer :", c.issuer.rfc4514_string())
            print("   valid  :", c.not_valid_before_utc, "->", c.not_valid_after_utc)
            print("   selfsigned:", c.subject == c.issuer)
            print("   sigalg :", c.signature_algorithm_oid._name)
        open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\asset_%s.der' % hashlib.sha1(der).hexdigest()[:8], 'wb').write(der)
except ImportError as ex:
    print("no cryptography:", ex)
    for typ, b64 in blocks:
        der = base64.b64decode(re.sub(rb'\s', b'', b64))
        print(typ, len(der), hashlib.sha256(der).hexdigest())
