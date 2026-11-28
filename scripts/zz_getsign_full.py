# -*- coding: utf-8 -*-
"""Full disasm of getSign JNI (0xed94-0xf134) focusing on tail where smiletozz used."""
import io, sys, os, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
so = os.path.join(W, "apks", "zz_decode", "lib", "arm64-v8a", "libsignLib.so")
data = open(so, "rb").read()
E = "<"
(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
 e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(E+"HHIQQQIHHHHHH", data, 16)
shdrs = [struct.unpack_from(E+"IIQQQQIIQQ", data, e_shoff + i*e_shentsize) for i in range(e_shnum)]
(sh_n, sh_t, sh_f, sh_a, sh_o, sh_sz, _, _, _, _) = shdrs[e_shstrndx]
shstr = data[sh_o:sh_o+sh_sz]
def secname(off):
    end = shstr.index(b"\0", off)
    return shstr[off:end].decode()
secs = {}
for tup in shdrs:
    (n, t, f, a, o, s, _, _, _, _) = tup
    secs[secname(n)] = (a, o, s)
import capstone
md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
text_va, text_off, text_sz = secs[".text"]
code = data[text_off:text_off+text_sz]
start, end = 0xed94, 0xf140
insns = list(md.disasm(code[start-text_va:end-text_va], start))
out = []
for ins in insns:
    out.append(f"{ins.address:#x}:\t{ins.mnemonic}\t{ins.op_str}")
txt = "\n".join(out)
open(os.path.join(W, "dynharvest", "getsign_full.txt"), "w", encoding="utf-8").write(txt)
print(txt)