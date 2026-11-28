#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 libsignLib.so (ARM32) 中定位「双缓冲 XOR 流」函数：搜索 EORS + 双 LDRB 的循环体。"""
import sys
from elftools.elf.elffile import ELFFile
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB

SO = r"F:\apk逆向,测试\转转\native\libsignLib.so"


def load():
    f = open(SO, "rb")
    e = ELFFile(f)
    text = e.get_section_by_name(".text")
    return f, e, text


def disasm(data, base, mode):
    md = Cs(CS_ARCH_ARM, mode)
    md.detail = False
    md.skipdata = True
    return list(md.disasm(data, base))


def main():
    f, e, text = load()
    data = text.data()
    base = text["sh_addr"]

    symtab = e.get_section_by_name(".dynsym")
    target = None
    for s in symtab.iter_symbols():
        if "getSign" in s.name:
            target = (s.name, s["st_value"], s["st_size"])
            print("[sym] %s @ 0x%x size=%d" % target)
    print("[.text] 0x%x size=0x%x" % (base, len(data)))

    for name, mode, label in ((CS_MODE_ARM, CS_MODE_ARM, "ARM"),
                              (CS_MODE_THUMB, CS_MODE_THUMB, "THUMB")):
        insns = disasm(data, base, mode)
        # 统计 EORS 出现位置
        eor = [i for i in insns if i.mnemonic.startswith("eor")]
        ldrb = [i for i in insns if i.mnemonic.startswith("ldrb")]
        print("[%s] insns=%d eor=%d ldrb=%d" % (label, len(insns), len(eor), len(ldrb)))
        if len(eor) and len(eor) < 60:
            for i in eor[:20]:
                print("    eor @0x%x  %s %s" % (i.address, i.mnemonic, i.op_str))

    # 直接反汇编 getSign 附近（两种模式各打印若干条）
    if target:
        _, va, size = target
        off = va - base
        chunk = data[off:off + max(size, 0x300)]
        for mode, label in ((CS_MODE_ARM, "ARM"), (CS_MODE_THUMB, "THUMB")):
            print("\n===== getSign disasm (%s) =====" % label)
            n = 0
            for i in disasm(chunk, va, mode):
                if n > 60:
                    break
                print("  0x%x  %-16s %s" % (i.address, "%s %s" % (i.mnemonic, i.op_str), ""))
                n += 1


if __name__ == "__main__":
    main()
