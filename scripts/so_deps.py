import subprocess, os, re

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so"
# use llvm-readelf if available else try python parsing of dynamic section
for tool in [r"D:\androidsdk\Sdk\ndk\*\toolchains\llvm\prebuilt\windows-x86_64\bin\llvm-readelf.exe"]:
    pass

def parse_elf_dyn(path):
    data = open(path, "rb").read()
    # ELF32 little endian
    e_shoff = int.from_bytes(data[0x20:0x24], "little")
    e_shentsize = int.from_bytes(data[0x2e:0x30], "little")
    e_shnum = int.from_bytes(data[0x30:0x32], "little")
    e_shstrndx = int.from_bytes(data[0x32:0x34], "little")
    # read section headers
    sh = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        sh.append(data[off:off+e_shentsize])
    # shstrtab
    shstr = sh[e_shstrndx]
    shstr_off = int.from_bytes(shstr[0x10:0x14], "little")
    shstr_size = int.from_bytes(shstr[0x14:0x18], "little")
    shstrtab = data[shstr_off:shstr_off+shstr_size]
    def getstr(off):
        end = shstrtab.find(b"\x00", off)
        return shstrtab[off:end].decode("utf-8", "replace")
    dyn_needed = []
    for s in sh:
        name_off = int.from_bytes(s[0:4], "little")
        name = getstr(name_off)
        if name == ".dynamic":
            doff = int.from_bytes(s[0x10:0x14], "little")
            dsz = int.from_bytes(s[0x14:0x18], "little")
            dyn = data[doff:doff+dsz]
            for i in range(0, len(dyn), 8):
                tag = int.from_bytes(dyn[i:i+4], "little")
                val = int.from_bytes(dyn[i+4:i+8], "little")
                if tag == 1:  # DT_NEEDED
                    dyn_needed.append(getstr(val))
    return dyn_needed

for fn in ["libencryptlog.so", "libconceal.so"]:
    p = os.path.join(SO, fn)
    print(f"[{fn}] DT_NEEDED:", parse_elf_dyn(p))

# check exported JNI symbols via raw scan
for fn in ["libencryptlog.so"]:
    data = open(os.path.join(SO, fn), "rb").read()
    for sym in [b"Java_com_zhuanzhuan_locallog_ZLogKeyChain_generateKey",
                b"Java_com_zhuanzhuan_locallog_ZLogConceal_getCipherKey",
                b"JNI_OnLoad"]:
        print(fn, sym.decode(), ":", data.count(sym))