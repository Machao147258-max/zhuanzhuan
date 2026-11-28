# -*- coding: utf-8 -*-
"""Pair each getSign args with its Result Pair from log; show full business samples; disasm getSign."""
import io, sys, os, re, subprocess, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
p = W + r"\dynharvest\zz_v5_captured.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

print("=== getSign args + Result pairs (full business samples) ===")
cnt = 0
for i, l in enumerate(lines):
    if "SignUtil.getSign" in l and "args:" in l:
        # gather args until [hook] Result or stack
        args = []
        res = None
        for j in range(i+1, min(i+16, len(lines))):
            t = lines[j]
            if "args[" in t or "args:" in t:
                m = re.search(r'args\[(\d+)\]\s*=\s*(.+)', t)
                if m:
                    args.append(m.group(2))
            if "Result:" in t and ("Pair{" in t or "=null" in t):
                res = t.split("Result:", 1)[1].strip()
                break
        if args or res:
            cnt += 1
            print(f"--- #{cnt}")
            for a in args:
                print("   arg:", a[:240])
            print("   res:", (res or "?")[:400])

# disasm getSign from arm64 so
so = None
for rootd, _, files in os.walk(os.path.join(W, "apks", "zz_decode", "lib")):
    for f in files:
        if f == "libsignLib.so" and "arm64" in rootd:
            so = os.path.join(rootd, f)
            break
print("\n[so]", so)
if so:
    # find symbol offset
    r = subprocess.run(["objdump", "-T", so], capture_output=True, text=True, errors="replace", timeout=60)
    for l in r.stdout.splitlines():
        if "Java_com_zhuanzhuan_sign_SignUtil_getSign" in l:
            print("[sym]", l.strip())
    # disasm whole text around symbol: use objdump -d and grep symbol then print next 400 lines
    r2 = subprocess.run(["objdump", "-d", so], capture_output=True, text=True, errors="replace", timeout=120)
    outl = r2.stdout.splitlines()
    idx = None
    for i, l in enumerate(outl):
        if "Java_com_zhuanzhuan_sign_SignUtil_getSign" in l and "<" in l:
            idx = i
            break
    if idx is not None:
        blob = "\n".join(outl[idx:idx+260])
        open(W + r"\dynharvest\signlib_getsig_disasm.txt", "w", encoding="utf-8").write(blob)
        print("[disasm saved] lines", idx, "->", idx+260)
        print(blob[:3000])