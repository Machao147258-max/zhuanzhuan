import re, os

# Parse libencryptlog.so .dynsym to find imported JNI symbols (arm32 ELF)
path = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libencryptlog.so"
data = open(path, "rb").read()

# ELF32 header
e_shoff = int.from_bytes(data[0x20:0x24], "little")
e_shentsize = int.from_bytes(data[0x2E:0x30], "little")
e_shnum = int.from_bytes(data[0x30:0x32], "little")
e_shstrndx = int.from_bytes(data[0x32:0x34], "little")

sections = []
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    sections.append(data[off:off+e_shentsize])

def sh(sec, field_off, size=4):
    return int.from_bytes(sections[sec][field_off:field_off+size], "little")

# section name string table
shstr_off = sh(e_shstrndx, 0x10)
shstr_size = sh(e_shstrndx, 0x14)
shstrtab = data[shstr_off:shstr_off+shstr_size]

def str_at(tab_off, off):
    end = tab_off + shstrtab[tab_off:].find(b"\x00", off)
    # actually simpler:
    pass

def get_shstr(off):
    end = shstrtab.find(b"\x00", off)
    return shstrtab[off:end].decode()

secmap = {}
for i, s in enumerate(sections):
    name_off = int.from_bytes(s[0:4], "little")
    name = get_shstr(name_off)
    secmap[name] = i

# .dynstr
dynstr_idx = secmap.get(".dynstr")
dynsym_idx = secmap.get(".dynsym")
dynstr_off = sh(dynstr_idx, 0x10)
dynstr_size = sh(dynstr_idx, 0x14)
dynstr = data[dynstr_off:dynstr_off+dynstr_size]
dynsym_off = sh(dynsym_idx, 0x10)
dynsym_size = sh(dynsym_idx, 0x14)
dynsym = data[dynsym_off:dynsym_off+dynsym_size]

def get_dynstr(off):
    end = dynstr.find(b"\x00", off)
    return dynstr[off:end].decode("utf-8", "replace")

print("== dynsym (name, type, bind, shndx) ==")
for i in range(0, len(dynsym), 16):
    ent = dynsym[i:i+16]
    st_name = int.from_bytes(ent[0:4], "little")
    st_info = ent[4]
    st_shndx = int.from_bytes(ent[14:16], "little")
    name = get_dynstr(st_name)
    if not name:
        continue
    typ = st_info & 0xF
    bind = st_info >> 4
    # only show FUNC/OBJECT with JNI or interesting
    if "Java_com" in name or "JNI" in name or "jni" in name:
        print(f"  name={name} type={typ} bind={bind} shndx={st_shndx}")
print("== all FUNC imports (shndx==0) ==")
for i in range(0, len(dynsym), 16):
    ent = dynsym[i:i+16]
    st_name = int.from_bytes(ent[0:4], "little")
    st_info = ent[4]
    st_shndx = int.from_bytes(ent[14:16], "little")
    name = get_dynstr(st_name)
    if not name or (st_info & 0xF) != 2:  # FUNC
        continue
    if st_shndx == 0:
        print("  IMP:", name)