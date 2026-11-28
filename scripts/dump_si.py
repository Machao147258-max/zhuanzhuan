# -*- coding: utf-8 -*-
"""dump SignInterceptor + SignResponseInterceptor 全部指令到文件"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
vm = DEX(open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes6.dex', 'rb').read())
targets = ('Lcom/wuba/zhuanzhuan/framework/network/interceptor/SignInterceptor;',
           'Lcom/wuba/zhuanzhuan/framework/network/interceptor/SignResponseInterceptor;',
           'Lcom/wuba/zhuanzhuan/framework/network/volley/SignRequestInterceptor;')
with open(OUT + r'\signinterceptor_dump.txt', 'w', encoding='utf-8') as f:
    for cls in vm.get_classes():
        if cls.get_name() not in targets:
            continue
        f.write('#### CLASS %s\n' % cls.get_name())
        for m in cls.get_methods():
            code = m.get_code()
            f.write('== METHOD %s %s\n' % (m.get_name(), m.get_descriptor()))
            if not code:
                continue
            bc = code.get_bc()
            try:
                for ins in bc.get_instructions():
                    f.write('   %s\n' % ins.get_output())
            except Exception as e:
                f.write('   <err %s>\n' % e)
print('done')