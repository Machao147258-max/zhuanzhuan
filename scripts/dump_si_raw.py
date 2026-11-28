# -*- coding: utf-8 -*-
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
vm = DEX(open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes6.dex', 'rb').read())
with open(OUT + r'\si_raw.txt', 'w', encoding='utf-8') as f:
    for cls in vm.get_classes():
        n = cls.get_name()
        if 'SignInterceptor' not in n:
            continue
        f.write('CLASS %s\n' % n)
        for m in cls.get_methods():
            c = m.get_code()
            f.write('== %s %s\n' % (m.get_name(), m.get_descriptor()))
            if not c:
                continue
            for ins in c.get_bc().get_instructions():
                f.write('  %s | ops=%s\n' % (ins.get_name(), ins.get_operands()))
print('ok')