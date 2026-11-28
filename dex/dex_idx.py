import os, struct, collections

DEXDIR = r"F:\apk逆向,测试\转转\dex"

def parse_dex(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"dex\n035\0":
        return None, None, None
    (string_ids_size, string_ids_off) = struct.unpack_from("<II", data, 0x38)
    (type_ids_size, type_ids_off) = struct.unpack_from("<II", data, 0x40)
    (class_defs_size, class_defs_off) = struct.unpack_from("<II", data, 0x60)
    # strings
    strings = []
    for i in range(string_ids_size):
        off = struct.unpack_from("<I", data, string_ids_off + i * 4)[0]
        p = off
        # skip ULEB128 length
        while data[p] & 0x80:
            p += 1
        p += 1
        end = data.index(b"\0", p)
        try:
            strings.append(data[p:end].decode("utf-8"))
        except Exception:
            strings.append("")
    # types
    types = []
    for i in range(type_ids_size):
        idx = struct.unpack_from("<I", data, type_ids_off + i * 4)[0]
        types.append(strings[idx])
    # classes
    classes = []
    for i in range(class_defs_size):
        class_idx = struct.unpack_from("<I", data, class_defs_off + i * 32)[0]
        classes.append(types[class_idx])
    return strings, types, classes

def main():
    pref = collections.Counter()
    per_dex = {}
    for fn in sorted(os.listdir(DEXDIR)):
        if not (fn.startswith("classes") and fn.endswith(".dex")):
            continue
        p = os.path.join(DEXDIR, fn)
        _, _, classes = parse_dex(p)
        per_dex[fn] = classes
        n = len(classes)
        print(f"{fn:16} {n:6} classes")

    targets = [
        "Lcom/zhuanzhuan/sign/",
        "Lcom/zhuanzhuan/module/anticrawler",
        "Lcom/zhuanzhuan/module/qtoken",
        "Lcom/zhuanzhuan/module/device/fingerprint",
        "Lcom/zhuanzhuan/module/device/",
        "Lcom/wuba/zhuanzhuan/framework/network",
        "Lcom/wuba/zhuanzhuan/framework/",
        "Lcom/secneo", "Lcom/secshell", "Lcom/ijiami", "Lcom/qihoo", "Lcom/tencent/stub",
        "Lcom/netease", "Lcom/naga", "Lcom/dodonew", "Lcom/baidu",
        "Lcom/stub", "Landroid/app/Application",
        "Lcom/zhuanzhuan/module/http",
    ]
    print("\n=== target package -> dex hit counts ===")
    for t in targets:
        hits = []
        for fn, classes in per_dex.items():
            c = sum(1 for x in classes if x.startswith(t))
            if c:
                hits.append(f"{fn}:{c}")
        print(f"  {t:48} -> {', '.join(hits) if hits else 'NONE'}")

    print("\n=== sample sign-ish classes ===")
    for fn, classes in per_dex.items():
        for x in classes:
            if x.lower().startswith("lcom/zhuanzhuan/sign") or "smiletozz" in x.lower() or x.lower().endswith("/signutil;"):
                print(f"  {fn}: {x}")

if __name__ == "__main__":
    main()