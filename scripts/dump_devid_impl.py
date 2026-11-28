# -*- coding: utf-8 -*-
import logging, os
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
vm = DEX(open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes2.dex', 'rb').read())
with open(OUT + r'\devid_impl.txt', 'w', encoding='utf-8') as f:
    for cls in vm.get_classes():
        if cls.get_name() not in ('Li/r0/m1/c/g;', 'Li/r0/m1/c/x;'):
            continue
        f.write('CLASS %s\n' % cls.get_name())
        for m in cls.get_methods():
            c = m.get_code()
            f.write('== METHOD %s %s\n' % (m.get_name(), m.get_descriptor()))
            if not c:
                f.write('   (no code)\n'); continue
            for ins in c.get_bc().get_instructions():
                f.write('   %s\n' % ins.get_output())
print('done')