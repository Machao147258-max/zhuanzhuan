# -*- coding: utf-8 -*-
"""Read strings at rodata offsets referenced by getSign disasm (fixed unpack)."""
import io, sys, os, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
so = os.path.join(W, "apks", "zz_decode", "lib", "arm64-v8a", "libsignLib.so")
data = open(so, "rb").read()
E = "<"
(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
 e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(E+"HHIQQQIHHHHHH", data, 16)
shdrs = []
secs = {}
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    shdrs.append(struct.unpack_from(E+"IIQQQQIIQQ", data, off))
(sh_name0, sh_type0, sh_flags0, sh_addr0, sh_offset0, sh_size0, _, _, _, _) = shdrs[e_shstrndx]
shstr_off, shstr_size = sh_offset0, sh_size0
shstr = data[shstr_off:shstr_off+shstr_size]
def secname(off):
    end = shstr.index(b"\0", off)
    return shstr[off:end].decode()

for tup in shdrs:
    (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, _, _, _, _) = tup
    n = secname(sh_name)
    secs[n] = (sh_addr, sh_offset, sh_size)
print("[sections]", {k: (hex(v[0]), hex(v[1]), hex(v[2])) for k, v in secs.items() if v[2]})

def read_cstr_at_va(va):
    for n, (addr, off, sz) in secs.items():
        if addr <= va < addr + sz:
            fo = off + (va - addr)
            end = data.find(b"\0", fo)
            end = min(end, fo+200) if end != -1 else fo+200
            try:
                return data[fo:end].decode("utf-8", errors="replace")
            except Exception as e:
                return f"<err {e}>"
    return None

refs = [0x296fb, 0x2970c, 0x29712, 0x2971b, 0x29799, 0x293e8, 0x297a4]
for va in refs:
    s = read_cstr_at_va(va)
    print(f"[{va:#x}]", repr(s) if s else "N/A")

ro = secs.get(".rodata")
if ro:
    raddr, roff, rsz = ro
    blob = data[roff:roff+rsz]
    strs = []
    cur = b""
    for b in blob:
        if b == 0:
            if len(cur) >= 4:
                try:
                    strs.append(cur.decode("utf-8"))
                except Exception:
                    pass
            cur = b""
        else:
            cur += bytes([b])
    out = [s for s in strs if all(32 <= ord(c) < 127 for c in s)]
    print("\n[.rodata strings (len>=4)]", len(out))
    for s in out:
        print("  ", repr(s)[:150])