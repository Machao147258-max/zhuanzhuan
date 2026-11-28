# -*- coding: utf-8 -*-
"""Retry with &-joined variants + sha1 of apk real signature; read SignUtil smali fully."""
import io, sys, os, re, hashlib, urllib.parse, json, subprocess, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
pairs = json.load(open(W + r"\dynharvest\zz_sign_pairs.json", encoding="utf-8"))
print("[pairs]", len(pairs))

def md5(s): return hashlib.md5(s.encode()).hexdigest()

# build &-joined variants: params like zzReqT=...zztk= -> split on '=' boundary heuristically
def amp_variants(ps):
    out = set()
    # pairs: key=value adjacent. match pattern key=valuekey=value...
    # general: split into (k1,v1)(k2,v2)...; reconstruct with &
    segs = re.findall(r'([A-Za-z0-9_\-\.]+)=([^=]+(?==|$))?', ps)
    # simpler: zip through
    toks = re.findall(r'([A-Za-z0-9_]+)=([^A-Za-z0-9_]*)(?=[A-Za-z0-9_]+=|$)', ps)
    if toks:
        out.add("&".join(f"{k}={v}" for k, v in toks))
    out.add(ps)  # raw no-&
    return out

salts = ["57245B122E927B9DDD4B01CD67B9202B96C3ABED", "smiletozz",
         "com.wuba.zhuanzhuan", "57245B122E927B9DDD4B01CD67B9202B96C3ABEDsmiletozz"]
found = 0
for pair in pairs[:6]:
    sign, ps = pair["sign"], pair["params"]
    for c in amp_variants(ps):
        for salt in salts:
            for core in (c, c + salt, salt + c, c + "&" + salt, salt + "&" + c, c + salt.lower(), salt.lower() + c):
                if md5(core) == sign:
                    print("[HIT]", sign, repr(c), repr(core))
                    found += 1
                    break
print("[found with amp]", found)

# 2. compute real APK signature SHA1 via apksigner/keytool
apk = glob.glob(os.path.join(W, "apks", "com_wuba_zhuanzhuan*.apk"))
print("[apk]", apk[:1])
if apk:
    r = subprocess.run(["keytool", "-printcert", "-jarfile", apk[0]], capture_output=True, text=True, errors="replace", timeout=120)
    print("=== keytool ===")
    print(r.stdout[:1500])
    if r.stderr:
        print("ERR", r.stderr[:300])