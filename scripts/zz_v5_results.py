# -*- coding: utf-8 -*-
"""Check Result lines in v5 capture: getString result plaintext, getSign result, rawQuery cursor."""
import io, sys, os, re, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
p = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

# All lines containing Result:
res = [l for l in lines if "Result:" in l]
print("[Result lines]", len(res))
rc = collections.Counter()
for l in res:
    m = re.search(r'Result:\s*(\S+)', l)
    rc[m.group(1) if m else "?"] += 1
for k, v in rc.most_common(12):
    print(f"  {v:5d}  {k[:100]}")

print("\n=== getString with Result (surrounding context) ===")
for i, l in enumerate(lines):
    if "SharedPreferencesImpl.getString" in l and "Result:" in l:
        print("  ", l.strip()[:300])
        if i+1 < len(lines):
            print("    +", lines[i+1].strip()[:200])
print("\n=== getSign with Result ===")
cnt = 0
for i, l in enumerate(lines):
    if "SignUtil.getSign" in l and "Result:" in l:
        print("  ", l.strip()[:300])
        cnt += 1
        if cnt > 10: break
print("\n=== rawQuery with Result ===")
cnt = 0
for i, l in enumerate(lines):
    if ("rawQuery" in l or "execSQL" in l) and "Result:" in l:
        print("  ", l.strip()[:300])
        cnt += 1
        if cnt > 8: break
# fallback: what does an SPC row look like exactly (arg key -> decoded base64)
print("\n=== decode pref keys + find values ===")
b64keys = {}
for l in lines:
    m = re.search(r'getString === \| args: \[([A-Za-z0-9+/=]+),', l)
    if m:
        k = m.group(1)
        try:
            import base64
            dk = base64.b64decode(k + "==").decode("utf-8", "replace")
        except Exception:
            dk = "<b64err>"
        b64keys[dk] = b64keys.get(dk, 0) + 1
for k, v in sorted(b64keys.items(), key=lambda x: -x[1])[:40]:
    print(f"  {v:4d}  decoded={k}")