# -*- coding: utf-8 -*-
"""Try decrypting zhitong encrypted prefs using captured cipher_key with known-plaintext XML header."""
import io, sys, os, base64, hashlib
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import unpad, pad
    HAVE = True
except ImportError:
    HAVE = False

W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
PREFS = os.path.join(W, "dynharvest", "utp_prefs")

XML_HDR = b"<?xml version='1.0' encoding='utf-8' standalone='yes' ?>"
print("pycryptodome:", HAVE)

keys = {
    "cipher_key_b64": base64.b64decode("LdKn6BLzsarEs5uBfnJVXEpVn2xjCluqSpYs+43mzvw="),
    "cl_jm_c9": b"T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg".ljust(32, b"\x00")[:32],
    "cl_jm_c3": b"KNQdLnJY".ljust(32, b"\x00"),
}

if HAVE:
    target = os.path.join(PREFS, "crypto.KEY_256.xml")
    data = open(target, "rb").read()
    head16 = data[:16]
    rest = data[16:]
    print("file size", len(data), "rest len", len(rest), "rest%%16=%d" % (len(rest) % 16))
    for kn, key in keys.items():
        if len(key) not in (16, 24, 32):
            print("skip", kn, len(key))
            continue
        # CBC with IV=head16
        try:
            c = AES.new(key, AES.MODE_CBC, iv=head16)
            pt = c.decrypt(rest)
            print("[CBC iv=head]", kn, "->", pt[:80])
        except Exception as e:
            print("[CBC]", kn, "err", e)
        # CTR with IV=head16
        try:
            c = AES.new(key, AES.MODE_CTR, nonce=b"", initial_value=head16)
            pt = c.decrypt(rest[:64])
            print("[CTR iv=head]", kn, "->", pt[:48])
        except Exception as e:
            print("[CTR]", kn, "err", e)
        # ECB
        try:
            c = AES.new(key, AES.MODE_ECB)
            pt = c.decrypt(rest[:64])
            print("[ECB]", kn, "->", pt[:48])
        except Exception as e:
            print("[ECB]", kn, "err", e)
        # CBC zero IV
        try:
            c = AES.new(key, AES.MODE_CBC, iv=b"\x00" * 16)
            pt = c.decrypt(rest[:64])
            print("[CBC zeroIV]", kn, "->", pt[:48])
        except Exception as e:
            print("[CBC zeroIV]", kn, "err", e)
else:
    print("need pycryptodome")