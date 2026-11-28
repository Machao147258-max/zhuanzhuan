# -*- coding: utf-8 -*-
"""Disasm internal funcs 0xd6a0 & 0xd7a0; locate smiletozz VA + all adrp refs to it."""
import io, sys, os, struct, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
so = os.path.join(W, "apks", "zz_decode", "lib", "arm64-v8a", "libsignLib.so")
data = open(so, "rb").read()
E = "<"
(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
 e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(E+"HHIQQQIHHHHHH", data, 16)
shdrs = []
for i in range(e_shnum):
    shdrs.append(struct.unpack_from(E+"IIQQQQIIQQ", data, e_shoff + i*e_shentsize))
(sh_n, sh_t, sh_f, sh_a, sh_o, sh_sz, _, _, _, _) = shdrs[e_shstrndx]
shstr = data[sh_o:sh_o+sh_sz]
def secname(off):
    end = shstr.index(b"\0", off)
    return shstr[off:end].decode()
secs = {}
for tup in shdrs:
    (n, t, f, a, o, s, _, _, _, _) = tup
    secs[secname(n)] = (a, o, s)

# locate 'smiletozz' VA
for n, (a, o, s) in secs.items():
    if n == ".rodata":
        idx = data.find(b"smiletozz", o, o+s)
        if idx != -1:
            print("[smiletozz VA]", hex(a + (idx - o)))
        # find all interesting strings with VA
        for pat in [b"57245B122E927B9DDD4B01CD67B9202B96C3ABED", b"0123456789ABCDEF", b"hex_sha"]:
            i2 = data.find(pat, o, o+s)
            if i2 != -1:
                print(f"[{pat[:20]} VA]", hex(a + (i2 - o)))

# disasm via capstone
import capstone
md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
text_va, text_off, text_sz = secs[".text"]
def disasm_at(va, size, tag):
    fo = text_off + (va - text_va)
    code = data[fo:fo+size]
    out = []
    for ins in md.disasm(code, va):
        out.append(f"{ins.address:#x}:\t{ins.mnemonic}\t{ins.op_str}")
    txt = "\n".join(out)
    open(os.path.join(W, "dynharvest", f"{tag}_capstone.txt"), "w", encoding="utf-8").write(txt)
    print(f"[{tag}] {len(out)} insns saved")
    return out

disasm_at(0xd6a0, 0x80, "fn_d6a0")
d7 = disasm_at(0xd7a0, 0x200, "fn_d7a0")
open(os.path.join(W, "dynharvest", "fn_d7a0_capstone.txt"), "w", encoding="utf-8").write("\n".join(d7))
print("\n".join(d7[:160]))