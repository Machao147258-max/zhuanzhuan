# -*- coding: utf-8 -*-
"""libhttpFileReader.so: 提取内嵌 PEM 证书 / 邻近字符串 / JNI 导出"""
import re, hashlib
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libhttpFileReader.so'
d = open(SO, 'rb').read()
print("size", len(d))

i = d.find(b'-----BEGIN CERTIFICATE-----')
print("PEM at file off 0x%x" % i if i >= 0 else "no PEM begin")
if i >= 0:
    j = d.find(b'-----END CERTIFICATE-----', i)
    pem = d[i:j + 25] if j > 0 else d[i:i + 2000]
    print("PEM length", len(pem))
    print(pem.decode('ascii', 'replace'))
    try:
        import base64
        b64 = b"".join(pem.split(b"\n")[1:-1]) if b"\n" in pem else pem.split(b"-----")[2]
        der = base64.b64decode(re.sub(rb'[^A-Za-z0-9+/=]', b'', b64))
        print("DER sha256:", hashlib.sha256(der).hexdigest())
        print("DER sha1  :", hashlib.sha1(der).hexdigest())
        open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\httpfile_cert.der', 'wb').write(der)
    except Exception as ex:
        print("der err", ex)

e = ELFFile(open(SO, 'rb'))
ds = e.get_section_by_name('.dynsym')
print("--- Java_ exports:")
for s in ds.iter_symbols():
    if s.name.startswith('Java_') or 'JNI_OnLoad' in s.name:
        print("   %-58s 0x%x sz=%d" % (s.name, s['st_value'], s['st_size']))
print("--- strings around PEM:")
lo = max(0, i - 400); hi = min(len(d), i + 2600)
for m in re.finditer(rb'[ -~]{5,}', d[lo:hi]):
    print("  0x%x %r" % (lo + m.start(), m.group()[:100]))
