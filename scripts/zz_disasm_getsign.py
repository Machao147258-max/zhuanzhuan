# -*- coding: utf-8 -*-
"""Use capstone to disasm aarch64 getSign JNI from .text via ELF parsing."""
import io, sys, os, struct, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
so = os.path.join(W, "apks", "zz_decode", "lib", "arm64-v8a", "libsignLib.so")

try:
    import capstone
    print("[capstone ok]", capstone.__version__)
except Exception as e:
    print("[capstone missing]", e)
    sys.exit(0)

data = open(so, "rb").read()
# parse ELF64 little endian
assert data[:4] == b"\x7fELF"
is64 = data[4] == 2
le = data[5] == 1
E = "<" if le else ">"
# ELF64 header layout
(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
 e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(E+"HHIQQQIHHHHHH", data, 16)
print(f"[elf] machine={e_machine} shoff={e_shoff} shnum={e_shnum} shstrndx={e_shstrndx}")

# section headers
shdrs = []
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link,
     sh_info, sh_addralign, sh_entsize) = struct.unpack_from(E+"IIQQQQIIQQ", data, off)
    shdrs.append((sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size))
# shstrtab
_, _, _, _, shstr_off, shstr_size = shdrs[e_shstrndx]
shstr = data[shstr_off:shstr_off+shstr_size]
def secname(off):
    end = shstr.index(b"\0", off)
    return shstr[off:end].decode()

text = None
for (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size) in shdrs:
    n = secname(sh_name)
    if n == ".text":
        text = (sh_addr, sh_offset, sh_size)
        print("[.text]", hex(sh_addr), hex(sh_offset), hex(sh_size))
        break

# symbol for getSign
symtab_off = symtab_size = strtab_off = None
for (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size) in shdrs:
    n = secname(sh_name)
    if n == ".symtab":
        symtab_off, symtab_size = sh_offset, sh_size
    if n == ".strtab":
        strtab_off = sh_offset
    if n == ".dynsym":
        dynsym_off, dynsym_size = sh_offset, sh_size
    if n == ".dynstr":
        dynstr_off = sh_offset
print("[symtab/dyn]", symtab_off, symtab_size, strtab_off)

def find_sym_dyn(name):
    for (tab_off, tab_sz, str_off_var) in ((dynsym_off, dynsym_size, dynstr_off), (symtab_off, symtab_size, strtab_off)):
        if not tab_off:
            continue
        strtab = data[str_off_var:]
        n = 24
        for i in range(tab_sz // n):
            off = tab_off + i * n
            (st_name, st_info, st_other, st_shndx, st_value, st_size) = struct.unpack_from(E+"IBBHQQ", data, off)
            if st_name:
                end = strtab.index(b"\0", st_name)
                s = strtab[st_name:end].decode(errors="replace")
                if s == name:
                    return st_value, st_size
    return None

addr_sym, size_sym = find_sym_dyn("Java_com_zhuanzhuan_sign_SignUtil_getSign")
print("[getSign sym]", hex(addr_sym) if addr_sym else None, hex(size_sym) if size_sym else None)

vaddr, foff, tsize = text
start = addr_sym - vaddr + foff
end = start + size_sym
code = data[start:end]
print("[code bytes]", len(code), "start file off", hex(start))

md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
md.detail = True
out = []
for ins in md.disasm(code, addr_sym):
    out.append(f"{ins.address:#x}:\t{ins.mnemonic}\t{ins.op_str}")
txt = "\n".join(out)
open(os.path.join(W, "dynharvest", "getsign_capstone.txt"), "w", encoding="utf-8").write(txt)
print("[saved] getsign_capstone.txt", len(out), "insns")
print("\n".join(out[:120]))