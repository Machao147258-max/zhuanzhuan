# -*- coding: utf-8 -*-
"""Full extraction: getString key->result pairs (base64 decode), getSign all rows check Result."""
import io, sys, os, re, base64, json, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = W + r"\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

# track current getString key, capture following Result line
cur = {}
pairs = []  # (key, raw_result, decoded)
for i, l in enumerate(lines):
    m = re.search(r'SharedPreferencesImpl\.getString === \| args: \[([^,]*),', l)
    if m:
        cur[i] = m.group(1)
        continue
    m2 = re.search(r'Result:\s*(\S+)', l)
    if m2 and cur:
        k = cur.pop(next(reversed(cur)))
        raw = m2.group(1)
        dec = ""
        try:
            dec = base64.b64decode(raw).decode("utf-8", "replace")
        except Exception:
            dec = "<undecodable>"
        pairs.append((k, raw, dec))

# aggregate by key
agg = collections.OrderedDict()
for k, raw, dec in pairs:
    try:
        kk = base64.b64decode(k + "===").decode("utf-8", "replace")
    except Exception:
        kk = k
    agg.setdefault(kk, []).append((raw, dec))

out = os.path.join(W, "dynharvest", "zz_v5_prefs_dump.txt")
with open(out, "w", encoding="utf-8") as f:
    for k, vals in agg.items():
        f.write(f"[{k}] x{len(vals)}\n")
        for raw, dec in vals[:6]:
            f.write(f"   raw={raw}  dec={dec}\n")

print("[pairs]", len(pairs), "[unique keys]", len(agg))
print("=== top prefs keys ===")
for k, v in sorted(agg.items(), key=lambda x: -len(x[1]))[:30]:
    print(f"  {len(v):4d}  {k}")
    for raw, dec in v[:2]:
        print(f"        -> {raw} | {dec[:80]}")

# getSign: check any Result after getSign rows
print("\n=== getSign result check ===")
gs_lines = [i for i, l in enumerate(lines) if "SignUtil.getSign" in l and "args" in l]
res_after_gs = 0
for i in gs_lines:
    for j in range(i+1, min(i+8, len(lines))):
        if "Result:" in lines[j]:
            print(f"  [{i}] near Result: {lines[j].strip()[:220]}")
            res_after_gs += 1
            break
print("[getSign rows with nearby Result]", res_after_gs, "/", len(gs_lines), "rows")