import re, sys

p = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured.txt"
data = open(p, "r", encoding="utf-8", errors="replace").read()

# find Signature.toByteArray blocks: look for lines containing signature hex
# captured format: try find "byte[545]" or hex starting 3082
lines = data.splitlines()
hexes = []
for i, ln in enumerate(lines):
    if "toByteArray" in ln or "Signature" in ln or "signature" in ln.lower():
        print(f"[ctx {i}] {ln[:160]}")
    m = re.search(r"3082021d[0-9a-f]{20,}", ln)
    if m:
        hexes.append(m.group(0))
# also long hex runs
big = re.findall(r"((?:30|31)82[0-9a-f]{4}[0-9a-f]{100,})", data)
print("\n== hex runs found ==")
for h in (big[:5]):
    print(len(h)//2, "bytes:", h[:64], "...")
    hexes.append(h)

# dedupe, pick longest
if hexes:
    longest = max(hexes, key=len)
    print("\nLONGEST hex len:", len(longest)//2, "bytes, start:", longest[:32])
    try:
        raw = bytes.fromhex(longest)
        open(r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\localsig_545.bin", "wb").write(raw)
        print("saved localsig_545.bin", len(raw))
    except Exception as e:
        print("fromhex err", e)
else:
    print("NO HEX FOUND - dump tail:")
    print("\n".join(lines[-40:]))