# -*- coding: utf-8 -*-
import io
p = r'F:\apk逆向,测试\转转\scripts\qiling_sign.py'
s = io.open(p, encoding='utf-8').read()

fixup = '''def fixup(emu):
    """补做动态链接器该做的事：
       1) 应用 R_ARM_RELATIVE 重定位（Qiling 无 ld.so 时不做）
       2) 把「本库内定义」的导入符号填入 GOT（如数据符号 app_sing_str）
       3) 把 p_sha1 指向本库 .data 中真正的期望签名串
    """
    import struct
    from elftools.elf.elffile import ELFFile
    ql, base = emu.ql, emu.base
    e = ELFFile(open(SO, "rb"))
    dynsym = e.get_section_by_name(".dynsym")
    syms = list(dynsym.iter_symbols())

    def rd32(va):
        return struct.unpack("<I", ql.mem.read(base + va, 4))[0]

    def wr32(va, val):
        ql.mem.write(base + va, struct.pack("<I", val & 0xFFFFFFFF))

    n_rel = n_got = 0
    for sec in e.iter_sections():
        if sec.name not in (".rel.dyn", ".rela.dyn"):
            continue
        for r in sec.iter_relocations():
            off, typ = r["r_offset"], r["r_info_type"]
            if typ == 23:                       # R_ARM_RELATIVE
                old = rd32(off)
                if old == 0 or old >= base:
                    continue
                wr32(off, base + old)
                n_rel += 1
            elif typ in (21, 22) and r["r_info_sym"]:   # JUMP_SLOT / GLOB_DAT
                sy = syms[r["r_info_sym"]]
                if sy["st_shndx"] in ("SHN_UNDEF", "SHN_ABS"):
                    continue
                wr32(off, base + sy["st_value"])
                n_got += 1
    print("fixup: rel=%d got=%d base=0x%x" % (n_rel, n_got, base))

    # 期望签名串：app_sing_str 是一个 char*，指向 .rodata 中的 40 位 SHA1
    for sy in syms:
        if sy.name == "app_sing_str" and sy["st_shndx"] not in ("SHN_UNDEF", "SHN_ABS"):
            ptr = rd32(sy["st_value"])
            sval = ql.mem.string(ptr) or ""
            print("fixup: app_sing_str @0x%x -> 0x%x %r" % (sy["st_value"], ptr, sval[:44]))
            if sval:
                emu.p_sha1 = ptr
            break


'''
anchor = 'def main('
assert anchor in s
s = s.replace(anchor, fixup + anchor, 1)

old_call = '    emu.setup()'
assert old_call in s
s = s.replace(old_call, '    emu.setup()\n    fixup(emu)', 1)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")
