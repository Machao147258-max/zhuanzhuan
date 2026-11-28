# -*- coding: utf-8 -*-
import os
from elftools.elf.elffile import ELFFile
B = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
targets = ['libsignLib.so', 'libencryptlog.so', 'libhttpFileReader.so', 'libzz-logic.so', 'libweconvert.so']
for t in targets:
    p = os.path.join(B, t)
    with open(p, 'rb') as f:
        e = ELFFile(f)
        print('=' * 20, t, '=' * 20)
        print('machine:', e['e_machine'], 'class:', e['e_ident']['EI_CLASS'], 'type:', e['e_type'])
        secs = {s.name: s for s in e.iter_sections()}
        for name in ('.dynsym', '.symtab'):
            if name in secs:
                symsec = secs[name]
                dynstr = secs['.dynstr'] if name == '.dynsym' else secs.get('.strtab')
                for sym in symsec.iter_symbols():
                    if sym.name and (sym['st_info']['type'] == 'FUNC' or sym['st_shndx'] != 'SHN_UNDEF'):
                        if sym['st_value'] or sym['st_info']['type'] == 'FUNC':
                            print('  %-28s addr=%08x size=%-6d' % (sym.name, sym['st_value'], sym['st_size']))
        # 需要导入的 libc 危险函数
        if '.dynsym' in secs:
            imp = [s.name for s in secs['.dynsym'].iter_symbols() if s['st_shndx'] == 'SHN_UNDEF' and s.name]
            dangerous = [n for n in imp if n in ('strcpy','strcat','sprintf','vsprintf','memcpy','strncpy','snprintf','strlen','memmove','malloc','free','fopen','fwrite','fread','read','write','recv','send','getenv','system','popen','dlopen','dlsym','rand','random','srand')]
            if dangerous:
                print('  imports[!]:', ', '.join(dangerous))
            print('  total imports:', len(imp))
print('DONE')