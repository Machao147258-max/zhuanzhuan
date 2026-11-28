# -*- coding: utf-8 -*-
from elftools.elf.elffile import ELFFile
SO = r'F:\apk逆向,测试\转转\native\libencryptlog.so'
e = ELFFile(open(SO, 'rb'))
ds = e.get_section_by_name('.dynsym')
print("dynsym count", ds.num_symbols())
for i, s in enumerate(ds.iter_symbols()):
    if not s.name:
        continue
    print("%3d %-50s val=0x%-6x sz=%-4d shndx=%-6s type=%s bind=%s" % (
        i, s.name, s['st_value'], s['st_size'], s['st_shndx'],
        s['st_info']['type'], s['st_info']['bind']))
