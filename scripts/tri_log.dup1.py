# -*- coding: utf-8 -*-
"""libencryptlog.so 快速 triage：导出符号 / 关键字符串 / 依赖"""
import re
from elftools.elf.elffile import ELFFile

SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
e = ELFFile(open(SO, 'rb'))
print("arch:", e.get_machine_arch(), "| class:", e['e_ident']['EI_CLASS'])
for s in e.iter_sections():
    if s.name in ('.dynsym', '.symtab'):
        names = [x.name for x in s.iter_symbols() if x.name]
        java = [n for n in names if n.startswith('Java_') or 'JNI_OnLoad' in n]
        print(s.name, "total", len(names), "| jni:", java)
dyn = e.get_section_by_name('.dynamic')
for t in dyn.iter_tags():
    if t.entry.d_tag in ('DT_NEEDED', 'DT_SONAME'):
        print(t.entry.d_tag, t.needed if hasattr(t, 'needed') else t.soname)

data = []
for s in e.iter_sections():
    if s.name in ('.rodata', '.data', '.data.rel.ro'):
        data.append((s.name, s['sh_addr'], s.data()))
for name, addr, blob in data:
    for m in re.finditer(rb'[ -~]{4,}', blob):
        t = m.group().decode()
        if any(k in t for k in ('ZLog', 'Conceal', 'key', 'Key', 'aes', 'AES', 'md5', 'sha', 'SHA', '%', 'log', 'Log')):
            print("%s 0x%x %r" % (name, addr + m.start(), t[:80]))
