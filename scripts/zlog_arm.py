# -*- coding: utf-8 -*-
import math
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
e = ELFFile(open(SO, 'rb'))
t = e.get_section_by_name('.text')
b = t.data()

def ent(x):
    from collections import Counter
    c = Counter(x)
    n = len(x)
    return -sum(v / n * math.log2(v / n) for v in c.values())

print("text size 0x%x entropy %.3f" % (len(b), ent(b)))
print("first 64 bytes:", b[:64].hex())
print("--- ARM mode @0xaed")
for i in Cs(CS_ARCH_ARM, CS_MODE_ARM).disasm(b[0xaed - t['sh_addr']:][:96], 0xaed):
    print("0x%04x: %-10s %s" % (i.address, i.mnemonic, i.op_str))
