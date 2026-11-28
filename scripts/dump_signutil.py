# -*- coding: utf-8 -*-
"""dump classes10 SignUtil 全部方法 + classes6 Li/f/a/a/a 类"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'

def dump(vm_path, targets, outfile):
    vm = DEX(open(vm_path, 'rb').read())
    with open(outfile, 'w', encoding='utf-8') as f:
        for cls in vm.get_classes():
            if cls.get_name() not in targets:
                continue
            f.write('#### CLASS %s\n' % cls.get_name())
            for m in cls.get_methods():
                code = m.get_code()
                f.write('== METHOD %s %s flags=0x%x\n' % (m.get_name(), m.get_descriptor(), m.get_access_flags()))
                if not code:
                    continue
                bc = code.get_bc()
                try:
                    for ins in bc.get_instructions():
                        f.write('   %s\n' % ins.get_output())
                except Exception as e:
                    f.write('   <err %s>\n' % e)
    print('wrote', outfile)

dump(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes10.dex',
     {'Lcom/zhuanzhuan/sign/SignUtil;'}, OUT + r'\signutil_dump.txt')
dump(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes6.dex',
     {'Li/f/a/a/a;'}, OUT + r'\p1_dump.txt')