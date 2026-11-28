# -*- coding: utf-8 -*-
"""SQLCipher v3 page1 decrypt check: salt=data[:16]; page1 ctext=data[16:16+4096]; iv=ctext[:16]; body=ctext[16:]
raw=pbkdf2_hmac_sha1(pass,salt,iter,64); aes_key=raw[:32]; hmac_key=raw[32:]
pt=aes_cbc_dec(aes_key, iv, body) -> expect 'SQLite format 3' start (or page data)
"""
import io, sys, os, hashlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# crypto backends
CRYPTO = None
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.backends import default_backend
    CRYPTO = 'cryptography'
except Exception:
    try:
        from Crypto.Cipher import AES
        CRYPTO = 'pycryptodome'
    except Exception:
        print('NO AES LIB'); sys.exit(1)
print('backend:', CRYPTO)

DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
dbs = ['utp_cg.db', 'utp_zx.db', 'utp_cl_jm_database.db', 'utp_dim.db', 'utp_gtc3.db', 'utp_pushg3.db']
cands = [
    ('c3', 'KNQdLnJY'),
    ('c9', 'T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg'),
    ('c7', '42B7E8F1D11C8FCE5DBD0442F054DC03'),
    ('c7lower', '42b7e8f1d11c8fce5dbd0442f054dc03'),
    ('a2', '3624aa50d78a438081dd670ae5391fb7'),
    ('a2full', '3624aa50d78a438081dd670ae5391fb71793187619076'),
    ('f5', 'dbe65c6161934a0382e3febf51145ca01793187619076'),
    ('sso', '370e147a3f5e428f98c2626ae4cefe8b'),
    ('zzsso', '16e645fea0d14ebaa4440d732736a012'),
    ('ct', '9202abc2342a02dafdc7f2fcaaad7870'),
    ('zzc9', 'AfSMT7BXlG1M2tkfcxawZ4ynQ8GdpCyn'),
    ('zzc3', 'tQL7drhS'),
    ('pkg', 'net.unitepower.zhitong'),
    ('com_short', 'unitepower'),
    ('app', 'zhitong'),
    ('uuid', 'ac08fe2c-d5a2-4bd8-8ee3-fd77a1d20a03'),
    ('did', '0025dc5c4ed64d90a0e0ac97dde11004'),
    ('e1', 'KNQdLnJY'),
    ('c3b64', ''),  # b64 variants handled below
]

def aes_cbc_dec(key, iv, ct):
    if CRYPTO == 'cryptography':
        c = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
        return c.update(ct) + c.finalize()
    return AES.new(key, AES.MODE_CBC, iv).decrypt(ct)

import base64
extra = []
extra.append(('c9b64dec', base64.b64decode('T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg')))
extra.append(('c3b64dec', base64.b64decode('KNQdLnJY==')))
extra.append(('c3md5', hashlib.md5(b'KNQdLnJY').hexdigest()))

for db in dbs:
    p = os.path.join(DL, 'dynharvest', db)
    if not os.path.exists(p):
        print('missing', p); continue
    data = open(p, 'rb').read()
    salt = data[:16]
    print('===== %s (%d B) salt=%s' % (db, len(data), salt.hex()))
    if len(data) < 16 + 4096:
        print('  too small'); continue
    ctext = data[16:16+4096]
    iv = ctext[:16]
    body = ctext[16:]
    for iters in (64000, 256000):
        for name, k in cands + extra:
            if isinstance(k, str):
                kb = k.encode('utf-8')
            else:
                kb = k
            try:
                raw = hashlib.pbkdf2_hmac('sha1', kb, salt, iters, 64)
            except Exception:
                continue
            try:
                pt = aes_cbc_dec(raw[:32], iv, body[:16])  # first 16 bytes of decrypted page1
            except Exception:
                continue
            # page1 of plaintext sqlite: start 'SQLite format 3\0' (16 bytes)
            if pt[:16] == b'SQLite format 3\x00':
                print('  *** MATCH key=%s iter=%d -> FULL DECRYPT POSSIBLE' % (name, iters))
            elif pt[:8] == b'SQLite f':
                print('  partial match?', pt.hex(), name)
print('done')