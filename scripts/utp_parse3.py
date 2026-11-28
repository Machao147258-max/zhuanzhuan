# -*- coding: utf-8 -*-
"""v2 parser: hook-regex uses DOT separator. Bind Result to preceding hook ctx."""
import io, sys, os, re
from collections import OrderedDict
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = os.path.join(W, "dynharvest", "utp_captured.txt")
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

hook_re = re.compile(r"\] === (\S+?)\.(\w+) ===(?: \| args: \[(.*?)\])?$")
res_re = re.compile(r"\]\s+Result:\s*(.*)$")

cur = None
records = []  # (hook, key, defv, result)
for l in lines:
    m = hook_re.search(l)
    if m:
        cls, meth, args = m.group(1), m.group(2), m.group(3)
        if args is None:
            cur = (cls + "." + meth, "", "")
            continue
        if "," in args:
            key, defv = args.split(",", 1)
        else:
            key, defv = args, ""
        cur = (cls + "." + meth, key.strip(), defv.strip())
        continue
    rm = res_re.search(l)
    if rm and cur:
        records.append((cur[0], cur[1], cur[2], rm.group(1).strip()))
        cur = None

print("total records with result:", len(records))
gs = [r for r in records if r[0].startswith("android.app.SharedPreferencesImpl.getString")]
print("getString with result:", len(gs))

umap = OrderedDict()
for cls, key, defv, res in gs:
    if key not in umap:
        umap[key] = (defv, res)
    elif not umap[key][1] and res:
        umap[key] = (defv, res)

out = ["### getString unique: %d (with value: %d)" % (len(umap), sum(1 for v in umap.values() if v[1]))]
for k, (d, r) in umap.items():
    out.append("KEY %-48s def=%-16r value=%r" % (k, d, r if r else None))
op = os.path.join(W, "utp_prefs_map.txt")
open(op, "w", encoding="utf-8").write("\n".join(out))

# also all other hook results (non db-path)
other = OrderedDict()
dbres = [r for r in records if "SQLiteDatabase: /data/user" in r[3]]
other_all = [r for r in records if "SQLiteDatabase: /data/user" not in r[3] and not r[0].startswith("android.app.SharedPreferencesImpl")]
for cls, key, defv, res in other_all:
    k = (cls, key)
    if k not in other:
        other[k] = res
out2 = ["### other hook results: %d (db-open results: %d)" % (len(other), len(dbres))]
for (cls, key), res in list(other.items())[:60]:
    out2.append("HOOK %-55s key=%-14r => %r" % (cls, key, res[:160]))
op2 = os.path.join(W, "utp_other_results.txt")
open(op2, "w", encoding="utf-8").write("\n".join(out2))

print("saved ->", op, "|", op2)
print("=== prefs with values ===")
for k, (d, r) in umap.items():
    if r:
        print("  %-44s = %r" % (k, r[:150]))
print("\n=== interesting other results ===")
for (cls, key), res in list(other.items())[:40]:
    if res:
        print("  %-55s = %r" % ((cls if not key else cls + " [" + key + "]"), res[:130]))