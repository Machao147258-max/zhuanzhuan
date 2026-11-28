import os, struct

DEXDIR = r"F:\apk逆向,测试\转转\dex"

def parse_dex(path):
    with open(path, "rb") as f:
        data = f.read()
    (string_ids_size, string_ids_off) = struct.unpack_from("<II", data, 0x38)
    (type_ids_size, type_ids_off) = struct.unpack_from("<II", data, 0x40)
    (class_defs_size, class_defs_off) = struct.unpack_from("<II", data, 0x60)
    strings = []
    for i in range(string_ids_size):
        off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
        p = off
        while data[p] & 0x80:
            p += 1
        p += 1
        end = data.index(b"\0", p)
        try:
            strings.append(data[p:end].decode("utf-8"))
        except Exception:
            strings.append("")
    types = []
    for i in range(type_ids_size):
        idx = struct.unpack_from("<I", data, type_ids_off + i * 4)[0]
        types.append(strings[idx])
    classes = []
    for i in range(class_defs_size):
        class_idx = struct.unpack_from("<I", data, class_defs_off + i * 32)[0]
        classes.append(types[class_idx])
    return classes

WANT = [
    "launchactivity", "application;", "fileReader", "volley",
    "signutil", "getsign", "anticrawler", "qtoken", "fingerprint",
    "zzreferer", "qtoken",
]

for fn in sorted(os.listdir(DEXDIR)):
    if not (fn.startswith("classes") and fn.endswith(".dex")):
        continue
    classes = parse_dex(os.path.join(DEXDIR, fn))
    hits = [c for c in classes if any(w in c.lower() for w in WANT)
            and not c.startswith("Landroidx/") and not c.startswith("Lkotlin")
            and not c.startswith("Lcom/facebook") and not c.startswith("Lio/")]
    if hits:
        print(f"### {fn} ({len(hits)} hits)")
        for c in sorted(hits)[:80]:
            print("   ", c)
