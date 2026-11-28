# -*- coding: utf-8 -*-
"""提取 libapp.so(Dart AOT) 中的 URL / 域名 / 密钥 / 路径模式"""
import re, sys, os

so = r"F:\apk逆向,测试\转转\jadx_out\resources\lib\armeabi-v7a\libapp.so"
outdir = r"F:\apk逆向,测试\转转\_analysis"
os.makedirs(outdir, exist_ok=True)

data = open(so, "rb").read()
print(f"[*] libapp.so size: {len(data)}")

# 提取 ASCII 可打印字符串 (>=6)
strs = re.findall(rb"[\x20-\x7e]{6,}", data)
strs = [s.decode("ascii", "ignore") for s in strs]
print(f"[*] total strings: {len(strs)}")

urls = [s for s in strs if re.search(r"https?://", s)]
domains = set()
for u in urls:
    m = re.search(r"https?://([^/\"\s]+)", u)
    if m:
        domains.add(m.group(1))

with open(os.path.join(outdir, "flutter_urls.txt"), "w", encoding="utf-8") as f:
    f.write("=== URL CONTAINING STRINGS ===\n")
    for u in sorted(set(urls)):
        f.write(u + "\n")
    f.write("\n=== DOMAINS ===\n")
    for d in sorted(domains):
        f.write(d + "\n")

# 密钥类模式
keys = [s for s in strs if re.search(r"(?i)(api[_-]?key|secret|token|password|passwd|private[_-]?key|access[_-]?key|app[_-]?id|aes|des|rsa)", s)]
with open(os.path.join(outdir, "flutter_secrets.txt"), "w", encoding="utf-8") as f:
    for k in sorted(set(keys)):
        f.write(k + "\n")

# 路径模式 /xx/yy
paths = [s for s in strs if re.match(r"^/[a-zA-Z0-9_\-/]{4,}$", s)]
with open(os.path.join(outdir, "flutter_paths.txt"), "w", encoding="utf-8") as f:
    for p in sorted(set(paths)):
        f.write(p + "\n")

print(f"[*] urls={len(set(urls))} domains={len(domains)} secrets_cand={len(set(keys))} paths={len(set(paths))}")
print("[*] done -> _analysis/flutter_*.txt")