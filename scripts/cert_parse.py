# -*- coding: utf-8 -*-
"""cert_parse.py — cryptography 深度解析 50 资产 TLS 证书 CN/SAN/有效期/签发者"""
import socket, ssl, json
from cryptography import x509
from cryptography.hazmat.backends import default_backend

HOSTS = [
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

def get_cert(host, port=443, timeout=8):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            with ctx.wrap_socket(s, server_hostname=host) as ss:
                der = ss.getpeercert(binary_form=True)
                return x509.load_der_x509_certificate(der, default_backend())
    except Exception as e:
        return ("ERR", type(e).__name__, str(e)[:60])

def main():
    out = []
    for h in HOSTS:
        rec = {"host": h}
        cert = get_cert(h)
        if isinstance(cert, tuple):
            rec["err"] = cert[1]
            out.append(rec)
            print("%-32s ERR %s %s" % (h, cert[1], cert[2]))
            continue
        try:
            cn = ""
            for attr in cert.subject:
                if attr.oid._name == "commonName":
                    cn = attr.value
            san = []
            try:
                ext = cert.extensions.get_extension_for_oid(x509.ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
                san = [v.value for v in ext.value]
            except Exception:
                pass
            rec["cn"] = cn
            rec["san"] = san[:12]
            rec["issuer"] = cert.issuer.rfc4514_string()[:80]
            rec["not_before"] = cert.not_valid_before_utc.isoformat()
            rec["not_after"] = cert.not_valid_after_utc.isoformat()
            rec["serial"] = str(cert.serial_number)[:14]
            out.append(rec)
            print("%-32s CN=%-28s NOTAFTER=%s SAN=%s" % (h, cn, rec["not_after"][:10], ",".join(str(x)[:30] for x in san[:4])))
        except Exception as e:
            rec["err"] = str(e)[:60]
            out.append(rec)
            print("%-32s PARSE_ERR %s" % (h, str(e)[:60]))
    with open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\cert_result.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()