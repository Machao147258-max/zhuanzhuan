# -*- coding: utf-8 -*-
"""Attack utp prefs fixed-16B-header deterministic encryption.
Candidates: cl_jm_c3 (8B), cl_jm_c9 (32B b64-like), md5/sha derivations, privacy-related hex
Modes: ECB / CBC(iv=header16) / CBC(iv=zeros) / CTR / CFB; offsets 16/48/80
Target: sensorsdata.xml (52740B, largest, has plaintext counterpart knowledge via getString) and cl_jm_file.xml
"""
import hashlib, io, sys, os, binascii
from Crypto.Cipher import AES
from Crypto.Util import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
dd = os.path.join(DL, 'dynharvest', 'utp_prefs')
out = []
log = out.append

HEADER16 = bytes.fromhex('f28cee39a4e56c0df531623537debcff')

def score(plain):
    if not plain: return 0
    # XML pref file plaintext usually starts with <?xml or <map>
    s = 0
    if plain.startswith(b'<?xml') or plain.startswith(b'<map') or plain.startswith(b'<string') or b'<map>' in plain[:200]:
        s += 100
    if b'name=' in plain[:500]:
        s += 50
    s += sum(1 for b in plain[:400] if 9 <= b <= 13 or 32 <= b < 127) / 4.0
    return s

key_cands = {}
def add(name, k):
    key_cands[name] = k

add('c3', b'KNQdLnJY')
add('c9', b'T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg')            # 32B raw
add('c9_b64dec', __import__('base64').b64decode(b'T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg'))  # may be 24B
add('e1', b'KNQdLnJY')
add('c7', bytes.fromhex('42B7E8F1D11C8FCE5DBD0442F054DC03'))  # hex32
add('c3_md5', hashlib.md5(b'KNQdLnJY').digest())
add('c9_md5', hashlib.md5(b'T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg').digest())
add('c3_sha256_16', hashlib.sha256(b'KNQdLnJY').digest()[:16])
add('c3_sha256_32', hashlib.sha256(b'KNQdLnJY').digest())
add('c9_sha256_16', hashlib.sha256(b'T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg').digest()[:16])
add('c9_sha256_32', hashlib.sha256(b'T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg').digest())
add('a2_hex', bytes.fromhex('3624aa50d78a438081dd670ae5391fb7'))  # first 32 hex of cl_jm_a2
add('f5_hex', bytes.fromhex('dbe65c6161934a0382e3febf51145ca0'))
add('5EF_b64', b'%370e147a3f5e428f98c2626ae4cefe8b')  # ssoconfigs value
add('2184_val', bytes.fromhex('65145e981e2530c02fa63b6abb156b84'))
add('public_key_ver', b'2.0')
add('uuid', b'8470c0c3-97ef-4bd2-99a1-e6355549a55f')
add('APP', b'net.unitepower.zhitong')

files = ['cl_jm_file.xml', 'sensorsdata.xml', 'uuid.xml', 'ssoconfigs.xml']
best = []

for fname in files:
    p = os.path.join(dd, fname)
    data = open(p, 'rb').read()
    for kname, key in key_cands.items():
        if len(key) not in (16, 24, 32):
            continue
        for off in (0, 16, 48, 80):
            ct = data[off:]
            ct = ct[:len(ct)//16*16]
            if len(ct) < 32:
                continue
            # ECB
            try:
                pt = AES.new(key, AES.MODE_ECB).decrypt(ct)
                s = score(pt)
                if s > 120:
                    best.append((s, fname, kname, 'ECB', off, pt[:120]))
            except Exception as e:
                pass
            # CBC iv=header
            try:
                pt = AES.new(key, AES.MODE_CBC, iv=HEADER16).decrypt(ct)
                s = score(pt)
                if s > 120:
                    best.append((s, fname, kname, 'CBC-hdr', off, pt[:120]))
            except Exception:
                pass
            # CBC iv=zeros
            try:
                pt = AES.new(key, AES.MODE_CBC, iv=b'\0'*16).decrypt(ct)
                s = score(pt)
                if s > 120:
                    best.append((s, fname, kname, 'CBC-0', off, pt[:120]))
            except Exception:
                pass
            # CTR
            try:
                pt = AES.new(key, AES.MODE_CTR, counter=Counter.new(128, initial_value=int.from_bytes(HEADER16, 'big'))).decrypt(ct)
                s = score(pt)
                if s > 120:
                    best.append((s, fname, kname, 'CTR-hdr', off, pt[:120]))
            except Exception:
                pass

best.sort(reverse=True)
log('=== top decrypt candidates ===')
for s, f, k, mode, off, pt in best[:30]:
    log('[%.0f] %s %s %s off=%d key=%s' % (s, f, k, mode, off))
    log('   pt: %r' % pt)
    log('')

log('=== score detail for c3/c9 on cl_jm_file (use to compare) ===')
data = open(os.path.join(dd, 'cl_jm_file.xml'), 'rb').read()
for kname, key in [('c3', b'KNQdLnJY'), ('c9_b64dec', __import__('base64').b64decode(b'T7zIQOmuRUMHYWQCkuqRhrB2O4n4ouAg'))]:
    if len(key) not in (16, 24, 32): 
        log('key %s len=%d skip' % (kname, len(key))); continue
    for mode in ('ECB','CBC-hdr'):
        for off in (16, 48):
            ct = data[off:]; ct = ct[:len(ct)//16*16]
            if mode == 'ECB':
                pt = AES.new(key, AES.MODE_ECB).decrypt(ct)
            else:
                pt = AES.new(key, AES.MODE_CBC, iv=HEADER16).decrypt(ct)
            log('  %s %s off=%d score=%.1f pt=%r' % (kname, mode, off, score(pt), pt[:60]))

with open(os.path.join(DL, 'test24_decattack.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('WROTE')