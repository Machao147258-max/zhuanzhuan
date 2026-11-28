# -*- coding: utf-8 -*-
"""Map PLT stub addresses -> dynsym names, then re-disassemble getSign with
real JNI function names annotated. This corrects the earlier mistake of
treating PLT stubs as internal functions."""
import io, sys, os, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
so = os.path.join(W, "apks", "zz_decode", "lib", "arm64-v8a", "libsignLib.so")
OUT = r"F:\apk逆向,测试\转转\_analysis\disasm\getsign_plt_annotated.txt"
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

plt_va, plt_off, plt_sz, _, _ = secs[".plt"]
rela_off_addr, rela_off, rela_sz, rela_link, rela_info = secs[".rela.plt"]
dynsym_va, dynsym_off, dynsym_sz, dynsym_link, dynsym_info = secs[".dynsym"]
dynstr_off = None
for (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link, sh_info) in shdrs:
    if sname(sh_name) == ".dynstr":
        dynstr_off = sh_offset
dynstr = data[dynstr_off:]
# build dynsym name table
sym_count = dynsym_sz // 24
syms = []
for i in range(sym_count):
    (st_name, st_info, st_other, st_shndx, st_value, st_size) = struct.unpack_from(E+"IBBHQQ", data, dynsym_off + i*24)
    nm = ""
    if st_name:
        end = dynstr.index(b"\0", st_name)
        nm = dynstr[st_name:end].decode(errors="replace")
    syms.append((st_name, st_info, st_value, nm))
# parse rela.plt: r_offset, r_info, r_addend ; sym index = r_info >> 32
plt_map = {}  # plt_entry_va -> symbol name
n_rela = rela_sz // 24
for i in range(n_rela):
    (r_offset, r_info, r_addend) = struct.unpack_from(E+"QQq", data, rela_off + i*24)
    sym_idx = r_info >> 32
    if sym_idx < len(syms) and syms[sym_idx][3]:
        # PLT entry i+1 (PLT[0] is resolver thunk)
        entry_va = plt_va + (i + 1) * 16
        plt_map[entry_va] = syms[sym_idx][3]
print("== PLT map (%d entries) ==" % len(plt_map))
for va in sorted(plt_map):
    print("  plt@%x -> %s" % (va, plt_map[va]))

# disasm getSign 0xed94..0xf150 with bl targets annotated from plt_map
import capstone
text_va, text_off, text_sz, _, _ = secs[".text"]
md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
start, end = 0xed94, 0xf150
code = data[text_off + (start - text_va): text_off + (end - text_va)]
lines = []
for ins in md.disasm(code, start):
    ann = ""
    if ins.mnemonic == "bl":
        tgt = int(ins.op_str.replace("#", ""), 0)
        if tgt in plt_map:
            ann = "  ; JNI: " + plt_map[tgt]
        elif text_va <= tgt < text_va + text_sz:
            ann = "  ; local func @%x" % tgt
    elif ins.mnemonic in ("adrp",) and False:
        pass
    lines.append("  0x%x: %-7s %-40s%s" % (ins.address, ins.mnemonic, ins.op_str, ann))
outtxt = "== PLT map ==\n" + "\n".join("  plt@%x -> %s" % (va, plt_map[va]) for va in sorted(plt_map)) + \
         "\n\n== getSign 0xed94..0xf150 (PLT annotated) ==\n" + "\n".join(lines)
open(OUT, "w", encoding="utf-8").write(outtxt)
print("\n[saved]", OUT, "| getSign insns:", len(lines))