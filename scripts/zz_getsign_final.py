# -*- coding: utf-8 -*-
"""Final authoritative disasm:
  - Java_getSign (0xed94..0xf124, 928B) with bl-target annotation
    (local dynsym names + PLT/JNI names)
  - getMD5 (0xeaf8..0xed44, 596B) - check if standard MD5 (consts)
  - get_app_sign_sha1 (0xdf88..0xe69c) header
Also dump InitVector-like constants referenced by getMD5 to classify hash.
"""
import io, sys, os, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
so = os.path.join(W, "apks", "zz_decode", "lib", "arm64-v8a", "libsignLib.so")
OUT = r"F:\apk逆向,测试\转转\_analysis\disasm\getsign_final.txt"
data = open(so, "rb").read()
E = "<"
(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
 e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(E+"HHIQQQIHHHHHH", data, 16)
shdrs = []
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link,
     sh_info, sh_addralign, sh_entsize) = struct.unpack_from(E+"IIQQQQIIQQ", data, off)
    shdrs.append((sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link, sh_info))
_, _, _, _, shstr_off, shstr_size, _, _ = shdrs[e_shstrndx]
shstr = data[shstr_off:shstr_off+shstr_size]
def sname(off):
    try:
        return shstr[off:shstr.index(b"\0", off)].decode(errors="replace")
    except Exception:
        return "?"
secs = {sname(n): (a, o, s, l, i) for (n, t, f, a, o, s, l, i) in shdrs}

# local defined symbol table (dynsym where shndx != SHN_UNDEF)
dynsym_off, dynsym_sz = secs[".dynsym"][1], secs[".dynsym"][2]
dynstr_off = secs[".dynstr"][1]
dynstr = data[dynstr_off:]
local_syms = {}
for i in range(dynsym_sz // 24):
    (st_name, st_info, st_other, st_shndx, st_value, st_size) = struct.unpack_from(E+"IBBHQQ", data, dynsym_off + i*24)
    if st_name and st_shndx != 0:
        end = dynstr.index(b"\0", st_name)
        nm = dynstr[st_name:end].decode(errors="replace")
        local_syms[st_value] = nm

# PLT mapping from .rela.plt (JUMP_SLOT) - interposed local or real imports
plt_va, plt_off, plt_sz, _, _ = secs[".plt"]
rela_off, rela_sz = secs[".rela.plt"][1], secs[".rela.plt"][2]
plt_map = {}
for i in range(rela_sz // 24):
    (r_offset, r_info, r_addend) = struct.unpack_from(E+"QQq", data, rela_off + i*24)
    sym_idx = r_info >> 32
    if sym_idx < dynsym_sz // 24:
        (st_name, st_info, st_other, st_shndx, st_value, st_size) = struct.unpack_from(E+"IBBHQQ", data, dynsym_off + sym_idx*24)
        if st_name:
            end = dynstr.index(b"\0", st_name)
            nm = dynstr[st_name:end].decode(errors="replace")
            plt_map[plt_va + (i + 1) * 16] = nm

def resolve(va):
    if va in local_syms:
        return "LOCAL: " + local_syms[va]
    if va in plt_map:
        return "PLT/JNI: " + plt_map[va]
    return None

text_va, text_off, text_sz, _, _ = secs[".text"]
import capstone
md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
md.detail = True

def dis(va_start, va_end):
    code = data[text_off + (va_start - text_va): text_off + (va_end - text_va)]
    lines = []
    for ins in md.disasm(code, va_start):
        ann = ""
        ops = ins.op_str
        if ins.mnemonic == "bl":
            tgt = int(ins.op_str.replace("#", ""), 0)
            r = resolve(tgt)
            if r:
                ann = "  ; -> " + r
        elif ins.mnemonic == "blr":
            ann = "  ; (indirect call via *env / GOT)"
        lines.append("  0x%x: %-7s %-42s%s" % (ins.address, ins.mnemonic, ops, ann))
    return lines

out = []
out.append("== symbols in range ==")
for va in sorted(local_syms):
    if 0xdb80 <= va <= 0xf140:
        out.append("  %x  %s" % (va, local_syms[va]))

out.append("\n== getMD5 0xeaf8..0xed44 (596B) ==")
out += dis(0xeaf8, 0xed44)
out.append("\n== Java_getSign 0xed94..0xf124 (928B) ==")
out += dis(0xed94, 0xf124)
out.append("\n== get_app_sign_sha1 header 0xdf88..0xe010 ==")
out += dis(0xdf88, 0xe010)

# constant scan: 32-bit words in .rodata for MD5 IV
ivs = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476]
sha1_ivs = [0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476, 0xc3d2e1f0]
ro_va, ro_off, ro_sz = secs[".rodata"][0], secs[".rodata"][1], secs[".rodata"][2]
out.append("\n== rodata constants (MD5/SHA1 IV search) ==")
for i in range(0, ro_sz - 3, 4):
    w = struct.unpack_from(E+"I", data, ro_off + i)[0]
    if w in ivs or w in sha1_ivs:
        out.append("  rodata+0x%x (VA %x): 0x%08x" % (i, ro_va + i, w))
open(OUT, "w", encoding="utf-8").write("\n".join(out))
print("saved", OUT, "lines", len(out))