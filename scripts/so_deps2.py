import os

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so"

def parse_elf(path):
    data = open(path, "rb").read()
    e_shoff = int.from_bytes(data[0x20:0x24], "little")
    e_shentsize = int.from_bytes(data[0x2E:0x30], "little")
    e_shnum = int.from_bytes(data[0x30:0x32], "little")
    e_shstrndx = int.from_bytes(data[0x32:0x34], "little")
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        secs.append(data[off:off+e_shentsize])
    def sh(i, f, sz=4):
        return int.from_bytes(secs[i][f:f+sz], "little")
    shstr_off, shstr_sz = sh(e_shstrndx, 0x10), sh(e_shstrndx, 0x14)
    shstr = data[shstr_off:shstr_off+shstr_sz]
    def sname(off):
        e = shstr.find(b"\x00", off)
        return shstr[off:e].decode()
    secmap = {}
    for i, s in enumerate(secs):
        nm = sname(int.from_bytes(s[0:4], "little"))
        secmap[nm] = i
    dynstr_off = sh(secmap[".dynstr"], 0x10)
    dynstr_sz = sh(secmap[".dynstr"], 0x14)
    dynstr = data[dynstr_off:dynstr_off+dynstr_sz]
    def dstr(off):
        e = dynstr.find(b"\x00", off)
        return dynstr[off:e].decode()
    dyn_off = sh(secmap[".dynamic"], 0x10)
    dyn_sz = sh(secmap[".dynamic"], 0x14)
    dyn = data[dyn_off:dyn_off+dyn_sz]
    needed = []
    for i in range(0, len(dyn), 8):
        tag = int.from_bytes(dyn[i:i+4], "little")
        val = int.from_bytes(dyn[i+4:i+8], "little")
        if tag == 1:
            needed.append(dstr(val))
    # exported FUNC symbols
    dynsym_off = sh(secmap[".dynsym"], 0x10)
    dynsym_sz = sh(secmap[".dynsym"], 0x14)
    syms = data[dynsym_off:dynsym_off+dynsym_sz]
    exports = []
    for i in range(0, len(syms), 16):
        ent = syms[i:i+16]
        st_name = int.from_bytes(ent[0:4], "little")
        st_info = ent[4]
        st_shndx = int.from_bytes(ent[14:16], "little")
        nm = dstr(st_name)
        if nm and (st_info & 0xF) == 2 and st_shndx != 0:  # STT_FUNC defined
            exports.append(nm)
    return needed, exports

for fn in ["libencryptlog.so", "libconceal.so", "libsignLib.so"]:
    p = os.path.join(SO, fn)
    if not os.path.exists(p):
        print(fn, "MISSING"); continue
    nd, ex = parse_elf(p)
    print(f"\n[{fn}] DT_NEEDED: {nd}")
    print(f"  exported FUNC ({len(ex)}):", ex[:40])

sig = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\localsig_545.bin"
print("\nlocalsig exists:", os.path.exists(sig), os.path.getsize(sig) if os.path.exists(sig) else 0)