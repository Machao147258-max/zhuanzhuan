# -*- coding: utf-8 -*-
"""Robust parse of LSP-U captured log: bind every Result line to the most recent hook context."""
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = os.path.join(W, "dynharvest", "utp_captured.txt")
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

hook_re = re.compile(r"=== (\S+?)#(\w+) === \| args: \[(.*?)\]$")
res_re = re.compile(r"\]\s+Result:\s*(.*)$")
cur = None  # (hook, key, defv)
records = []  # (hook, key, defv, result)
for l in lines:
    m = hook_re.search(l)
    if m:
        cls, meth, args = m.group(1), m.group(2), m.group(3)
        # args = key, defv (defv may contain commas; split at first comma)
        if "," in args:
            key, defv = args.split(",", 1)
        else:
            key, defv = args, ""
        cur = (cls + "#" + meth, key.strip(), defv.strip())
        continue
    rm = res_re.search(l)
    if rm and cur:
        # skip pure SQLiteDatabase-open results for db path (those belong to other hooks)
        records.append((cur[0], cur[1], cur[2], rm.group(1).strip()))
        cur = None

print("total records with result:", len(records))

# Only getString records
gs = [r for r in records if r[0].startswith("android.app.SharedPreferencesImpl#getString")]
print("getString with result:", len(gs))

# dedupe by key, keep first non-empty
from collections import OrderedDict
umap = OrderedDict()
for cls, key, defv, res in gs:
    if key not in umap:
        umap[key] = (defv, res)
    elif not umap[key][1] and res:
        umap[key] = (defv, res)

out = []
out.append("### getString unique keys with result: %d / total unique %d" % (sum(1 for v in umap.values() if v[1]), len(umap)))
for k, (d, r) in umap.items():
    out.append("KEY %-45s def=%-20r value=%r" % (k, d, r if r else None))
# Also dump other hooks with results (non-db path)
other = {}
for cls, key, defv, res in records:
    if "SQLiteDatabase: /data/user" in res:
        continue
    okey = (cls, key)
    if okey not in other:
        other[okey] = res
out.append("\n### other hooks with non-path results: %d" % len(other))
for (cls, key), res in list(other.items())[:80]:
    out.append("HOOK %-60s key=%r => %r" % (cls, key, res[:200]))

op = os.path.join(W, "utp_getstring_map2.txt")
open(op, "w", encoding="utf-8").write("\n".join(out))
print("saved ->", op)
print("--- preview (keys with values) ---")
for k, (d, r) in umap.items():
    if r:
        print("  %s = %r" % (k, r[:160]))