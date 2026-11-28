# -*- coding: utf-8 -*-
"""Deep-dive captured log: TOKEN lines, NetCap full format, unique hook names, URLs."""
import io, sys, os, re, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\dynharvest\zz_captured_live.txt"
txt = open(p, encoding="utf-8", errors="replace").read()
lines = txt.splitlines()

# unique hook markers
hooks = collections.Counter()
for l in lines:
    m = re.search(r'=== (\S+) ===', l)
    if m:
        hooks[m.group(1)] += 1
print("=== hooks seen ===")
for k, v in hooks.most_common(40):
    print(f"  {v:6d}  {k}")

# all target URLs
urls = collections.Counter()
for l in lines:
    m = re.search(r'\[NetCap\]\[(REQ|CHAIN-FINAL)\]\s+\w+ (https?://\S+)', l)
    if m:
        urls[(m.group(1), m.group(2))] += 1
print("\n=== URLs (top 40) ===")
for (t, u), v in urls.most_common(40):
    print(f"  {v:5d} [{t}] {u[:150]}")

# TOKEN lines sample
print("\n=== TOKEN-ish lines (first 40) ===")
cnt = 0
for l in lines:
    if re.search(r'(token|Token|TOKEN|session|Session|uuid|UUID|deviceId|DeviceId|device_id)', l) and "NetCap" not in l:
        print("  ", l.strip()[:240])
        cnt += 1
        if cnt >= 40:
            break

# File system / DB paths in log
print("\n=== db/files paths ===")
cnt = 0
for l in lines:
    if re.search(r'(/data/|\.db|\.xml|shared_prefs|databases)', l):
        print("  ", l.strip()[:220])
        cnt += 1
        if cnt >= 20:
            break