# -*- coding: utf-8 -*-
"""Pull zhitong captured log + parse getString key->value map + try opening utp dbs."""
import subprocess, io, sys, os, re, sqlite3, glob

W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
ADB = r"D:\androidsdk\Sdk\platform-tools\adb.exe"

def adb(args, timeout=60):
    try:
        r = subprocess.run([ADB, "-s", "127.0.0.1:16416"] + args, capture_output=True, timeout=timeout)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    except Exception as e:
        return -1, "", str(e)

# 1. ensure connection
rc, out, err = adb(["connect", "127.0.0.1:16416"])
print("[adb connect]", rc, out.strip(), err.strip())

# 2. pull captured log
dest = os.path.join(W, "dynharvest", "utp_captured.txt")
rc, out, err = adb(["pull", "/data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt", dest], timeout=120)
print("[pull captured]", rc, out.strip(), err.strip(), "->", dest if os.path.exists(dest) else "MISSING")

# 3. parse getString pairs
if os.path.exists(dest):
    data = open(dest, "rb").read()
    try:
        txt = data.decode("utf-8", "replace")
    except Exception:
        txt = data.decode("latin-1", "replace")
    lines = txt.splitlines()
    # find patterns: "=== android.app.SharedPreferencesImpl.getString === | args: [key, def]" then possibly "Result: ..."
    pairs = {}
    i = 0
    n = len(lines)
    raw_pairs = []
    while i < n:
        m = re.search(r"=== (android\.app\.SharedPreferencesImpl)\.(getString)\s*=== \| args: \[(.*?)\]", lines[i])
        if m:
            args = m.group(3)
            # args format: key, defvalue  (def may contain commas - split on last ", " ? use split with maxsplit)
            # find following non-stack line that has "Result:"
            j = i + 1
            res = None
            while j < n and j < i + 20:
                lj = lines[j]
                if "Stack:" in lj or "GenericHook" in lj or "LSP-U" not in lj:
                    j += 1
                    continue
                rm = re.search(r"Result:\s*(.*)", lj)
                if rm:
                    res = rm.group(1).strip()
                    break
                if "===" in lj:
                    break
                j += 1
            raw_pairs.append((args, res))
        i += 1
    # dedupe by key
    from collections import OrderedDict
    umap = OrderedDict()
    for args, res in raw_pairs:
        # key is first token before comma; def may contain commas
        if "," in args:
            key, deft = args.split(",", 1)
        else:
            key, deft = args, ""
        key = key.strip()
        if key not in umap:
            umap[key] = (deft.strip(), res)
    print("=== getString unique keys: %d (raw pairs %d) ===" % (len(umap), len(raw_pairs)))
    outl = []
    for k, (d, r) in umap.items():
        outl.append("KEY: %s | def=%r | value=%r" % (k, d, (r if r else "(no Result line)")))
    op = os.path.join(W, "utp_getstring_map.txt")
    open(op, "w", encoding="utf-8").write("\n".join(outl))
    print("saved map ->", op)
    # print keys with non-null result (values)
    print("--- keys WITH captured values ---")
    for k, (d, r) in umap.items():
        if r and "(no Result" not in r:
            print("  %s = %s" % (k, r[:400]))
else:
    print("captured file not present, skip parse")

# 4. try opening utp dbs
print("\n=== utp db offline open test ===")
for db in sorted(glob.glob(os.path.join(W, "dynharvest", "utp_*.db")) + glob.glob(os.path.join(W, "dynharvest", "*utp*.db"))):
    try:
        con = sqlite3.connect(db)
        cur = con.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tabs = [r[0] for r in cur.fetchall()]
        info = ";".join(tabs[:12])
        sizes = {}
        for t in tabs[:12]:
            try:
                cur.execute("SELECT COUNT(*) FROM \"%s\"" % t)
                sizes[t] = cur.fetchone()[0]
            except Exception:
                sizes[t] = -1
        print("[OK ] %s tables=%d | %s" % (os.path.basename(db), len(tabs), info))
        print("     counts:", {k: v for k, v in list(sizes.items())[:8]})
        con.close()
    except Exception as e:
        # check if SQLCipher header
        with open(db, "rb") as f:
            hdr = f.read(16)
        print("[ERR] %s -> %s | hdr=%s" % (os.path.basename(db), str(e)[:90], hdr.hex()))