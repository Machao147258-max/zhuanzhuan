# -*- coding: utf-8 -*-
"""Analyze v5 capture: new hooks counts + samples."""
import io, sys, os, re, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\dynharvest\zz_v5_captured.txt"
txt = open(p, encoding="utf-8", errors="replace").read()
lines = txt.splitlines()
hooks = collections.Counter()
for l in lines:
    m = re.search(r'===== (\S+) =====', l) or re.search(r'=== (\S+) ===', l)
    if m:
        hooks[m.group(1)] += 1
print("=== hooks ===")
for k, v in hooks.most_common(30):
    print(f"  {v:6d}  {k}")

def samples(pat, n=25, exclude=None):
    out = []
    for l in lines:
        if re.search(pat, l):
            if exclude and re.search(exclude, l): continue
            out.append(l.strip())
            if len(out) >= n: break
    return out

print("\n=== SQL samples ===")
for s in samples(r'(CREATE TABLE|SELECT |select |INSERT INTO|insert into|DELETE FROM|drop table|PRAGMA|pragma )'):
    print("  ", s[:260])

print("\n=== PREF samples ===")
for s in samples(r'SharedPreferencesImpl\.getString|getString\('):
    print("  ", s[:260])

print("\n=== SignUtil samples ===")
for s in samples(r'SignUtil'):
    print("  ", s[:260])

# error / failed hook signs
print("\n=== FAILED/ERROR lines ===")
errs = collections.Counter()
for l in lines:
    if re.search(r'(FAILED|#exact|Error|EXCEPTION|unable|Cannot)', l):
        errs[l.strip()[:120]] += 1
for k, v in errs.most_common(15):
    print(f"  {v:4d}  {k}")