# -*- coding: utf-8 -*-
"""Deep-disasm getSign inner functions + dump rodata key strings.
Functions:
  0xd6a0  (called twice from getSign: arg1 differs)
  0xd7a0  (called with params)
  0xd960  (getMD5 - final digest)
  0xdae0  (alloc out buffer size w24)
  0xd800 / 0xd940 (prologue helpers)
"""
import io, sys, os, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
W = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19"
so = os.path.join(W, "apks", "zz_decode", "lib", "arm64-v8a", "libsignLib.so")
OUT = r"F:\apk逆向,测试\转转\_analysis\disasm\getsign_inner_deep.txt"

import capstone
data = open(so, "rb").read()
E = "<"
(e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize,
 e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(E+"HHIQQQIHHHHHH", data, 16)
shdrs = []
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size, sh_link,
     sh_info, sh_addralign, sh_entsize) = struct.unpack_from(E+"IIQQQQIIQQ", data, off)
    shdrs.append((sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size))
_, _, _, _, shstr_off, shstr_size = shdrs[e_shstrndx]
shstr = data[shstr_off:shstr_off+shstr_size]
def secname(off):
    end = shstr.index(b"\0", off)
    return shstr[off:end].decode()

secs = {}
for (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size) in shdrs:
    try:
        n = secname(sh_name)
    except Exception:
        continue
    secs[n] = (sh_addr, sh_offset, sh_size)

text_va, text_off, text_sz = secs[".text"]
ro_va, ro_off, ro_sz = secs.get(".rodata", (None, None, None))
print("[.text]", hex(text_va), hex(text_off), hex(text_sz))
print("[.rodata]", hex(ro_va) if ro_va else None, hex(ro_off) if ro_off else None, hex(ro_sz) if ro_sz else None)

def va2off(va: int):
    if text_va <= va < text_va + text_sz:
        return text_off + (va - text_va)
    if ro_va and ro_va <= va < ro_va + ro_sz:
        return ro_off + (va - ro_va)
    return None

def cstr(va: int, maxlen=128):
    off = va2off(va)
    if off is None:
        return "<unmapped>"
    end = data.index(b"\0", off, off + maxlen)
    s = data[off:end]
    try:
        return s.decode("utf-8")
    except Exception:
        return repr(s)

print("\n=== rodata strings referenced by getSign ===")
for va in (0x29000+0x6fb, 0x29000+0x70c, 0x29000+0x712, 0x29000+0x71b,
           0x29000+0x799, 0x29000+0x3e8, 0x29000+0x7a5, 0x29398, 0x297a5):
    print("  @%05x: %r" % (va, cstr(va)))

md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
md.detail = True

def disasm_range(va_start, va_end, label):
    off = va2off(va_start)
    if off is None:
        print("!! cannot map", hex(va_start))
        return
    size = va_end - va_start
    code = data[off:off+size]
    lines = []
    insns = list(md.disasm(code, va_start))
    out_ins = set()
    for ins in insns:
        out_ins.add(ins.address)
        # annotate literal loads / adrp targets when they are rodata refs
        ann = ""
        if ins.mnemonic in ("adrp",):
            for op in ins.operands:
                if op.type == capstone.arm64.ARM64_OP_REG and op.shift.type == capstone.arm64.ARM64_SFT_INVALID:
                    pass
        if ins.mnemonic == "bl":
            tgt = int(ins.op_str.replace("#", ""), 0)
            if text_va <= tgt < text_va + text_sz:
                ann = "  ; -> func @%x" % tgt
        lines.append("  0x%x: %-8s %s%s" % (ins.address, ins.mnemonic, ins.op_str, ann))
    # also resolve adrp+add pairs referencing rodata
    print("\n=== %s [%x - %x] (%d insns) ===" % (label, va_start, va_end, len(lines)))
    print("\n".join(lines))
    return lines

all_lines = []
with open(OUT, "w", encoding="utf-8") as f:
    for va_s, va_e, lbl in (
        (0xd6a0, 0xd7a0, "func 0xd6a0 (XOR operand generator #1)"),
        (0xd7a0, 0xd800, "func 0xd7a0 (params converter)"),
        (0xd960, 0xda00, "func 0xd960 (getMD5)"),
        (0xdae0, 0xdb80, "func 0xdae0 (alloc)"),
        (0xd800, 0xd880, "func 0xd800 (prologue helper)"),
        (0xd940, 0xd960, "func 0xd940 (prologue helper)"),
    ):
        try:
            L = disasm_range(va_s, va_e, lbl)
            f.write("\n".join(L) + "\n")
        except Exception as e:
            f.write("ERR %s: %r\n" % (lbl, e))
print("\n[saved]", OUT)