# -*- coding: utf-8 -*-
import logging, os
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
jobs = [
    (r'F:\apk逆向,测试\转转\_analysis\dex_all\classes3.dex', 'Li/f/a/a/a;', OUT + r'\p1_class3.txt'),
    (r'F:\apk逆向,测试\转转\_analysis\dex_all\classes6.dex', 'Li/p0/d/y1/w;', OUT + r'\devid_class6.txt'),
]
for dexpath, tgt, outp in jobs:
    vm = DEX(open(dexpath, 'rb').read())
    found = False
    with open(outp, 'w', encoding='utf-8') as f:
        for cls in vm.get_classes():
            n = cls.get_name()
            if tgt in n:
                found = True
                f.write('CLASS FOUND: %s\n' % n)
                for m in cls.get_methods():
                    c = m.get_code()
                    f.write('== METHOD %s %s\n' % (m.get_name(), m.get_descriptor()))
                    if not c:
                        f.write('   (no code)\n')
                        continue
                    for ins in c.get_bc().get_instructions():
                        f.write('   %s\n' % ins.get_output())
        f.write('FOUND=%s\n' % found)
    print(os.path.basename(dexpath), tgt, 'found=', found)