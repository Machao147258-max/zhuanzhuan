import struct, sys

def parse_dex_classes(path):
    with open(path, 'rb') as f:
        data = f.read()
    if data[:8] != b'dex\n035\0' and data[:8] != b'dex\n037\0' and data[:8] != b'dex\n038\0' and data[:8] != b'dex\n039\0':
        print("[!] not dex magic:", data[:8])
        return
    # header: string_ids_size@56, string_ids_off@60, type_ids_size@64, type_ids_off@68,
    # class_defs_size@96, class_defs_off@100
    str_sz, str_off = struct.unpack_from('<II', data, 56)
    type_sz, type_off = struct.unpack_from('<II', data, 64)
    cls_sz, cls_off = struct.unpack_from('<II', data, 96)
    print(f"strings={str_sz} types={type_sz} classes={cls_sz}")
    strings = []
    for i in range(str_sz):
        off = struct.unpack_from('<I', data, str_off + i*4)[0]
        end = data.index(b'\0', off)
        strings.append(data[off:end].decode('utf-8', 'replace'))
    types = []
    for i in range(type_sz):
        idx = struct.unpack_from('<I', data, type_off + i*4)[0]
        types.append(strings[idx])
    cls_names = []
    for i in range(cls_sz):
        class_idx = struct.unpack_from('<I', data, cls_off + i*32)[0]
        cls_names.append(types[class_idx])
    return cls_names

if __name__ == '__main__':
    path = sys.argv[1]
    names = parse_dex_classes(path)
    if names is None:
        sys.exit(1)
    print(f"=== total classes: {len(names)} ===")
    # filter module own classes vs xposed stubs
    own = [n for n in names if 'lsp/universal' in n]
    stub = [n for n in names if 'robv' in n or 'xposed' in n]
    print("--- own classes ---")
    for n in own: print(" ", n)
    print("--- xposed-ish / robv classes (definitions in THIS dex) ---")
    for n in stub: print(" ", n)
    print("--- first 30 all ---")
    for n in names[:30]: print(" ", n)