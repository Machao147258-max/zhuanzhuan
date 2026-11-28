# -*- coding: utf-8 -*-
"""Scan whole .text for adrp->rodata refs to smiletozz/57245B/hex-table; find referencing funcs."""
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

# decode all instructions, track adrp reg->page then add imm -> target VA
insns = list(md.disasm(code, text_va))
adrp_val = {}
print("[total insns]", len(insns))
# find matches where add x, x, #imm resolves to our targets
targets = {0x297a5: "smiletozz", 0x29398: "SHA1_57245B", 0x296ef: "hex_sha", 0x297af: "hex_table", 0x296fb:"hex_sha2"}
hits = []
i = 0
while i < len(insns):
    ins = insns[i]
    m = ins.mnemonic
    op = ins.op_str
    if m == "adrp":
        parts = op.split(",")
        if len(parts) == 2:
            reg = parts[0].strip()
            page = int(parts[1].strip().lstrip("#"), 16) if parts[1].strip().startswith("#0x") else None
            if page is None:
                page = int(parts[1].strip().lstrip("#"))
            adrp_val[reg] = page
    elif m == "add" and "x" in op:
        # format: x1, x1, #imm
        parts = op.replace(" ", "").split(",")
        if len(parts) == 3 and parts[1].startswith(parts[0][:3] if False else "x"):
            src = parts[1]
            try:
                imm = int(parts[2].lstrip("#"), 16) if parts[2].startswith("#0x") else int(parts[2].lstrip("#"))
            except Exception:
                imm = None
            if src in adrp_val and imm is not None:
                va = adrp_val[src] + imm
                if va in targets:
                    # find function start: nearest preceding ret / (nearest symbol)? use prev insn scan
                    fs = ins.address
                    # walk back to function start (previous alignment or bl target detection: simple: look for previous 'ret')
                    j = i - 1
                    while j > 0 and insns[j].mnemonic != "ret" and insns[j].address > fs - 0x400:
                        fs = insns[j].address
                        j -= 1
                    hits.append((ins.address, targets[va], va, fs))
                    print(f"[HIT] insn@{ins.address:#x} -> {targets[va]} ({va:#x}) in func~{fs:#x}")
    i += 1

print("[hits total]", len(hits))
# group by func start
for h in hits:
    print("  ", h)