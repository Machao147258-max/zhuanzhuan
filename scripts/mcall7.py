# -*- coding: utf-8 -*-
"""classes6: 探测 invoke 指令 get_ref/get_output 形态 + 全量匹配 SignUtil 调用方"""
import logging, re
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

vm = DEX(open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes6.dex', 'rb').read())
probe = True
hits = {}
n_invoke = 0
for cls in vm.get_classes():
    cname = cls.get_name()
    for m in cls.get_methods():
        code = m.get_code()
        if not code:
            continue
        bc = code.get_bc()
        try:
            it = bc.get_instructions()
        except Exception:
            continue
        for ins in it:
            nm = ins.get_name()
            if nm.startswith('invoke'):
                n_invoke += 1
                if probe and n_invoke == 1:
                    try:
                        r = ins.get_ref()
                        print('REF sample:', type(r), repr(r))
                    except Exception as ex:
                        print('get_ref err:', ex)
                    try:
                        print('OUT sample:', ins.get_output())
                    except Exception as ex:
                        print('get_output err', ex)
                    probe = False
            try:
                out = ins.get_output()
            except Exception:
                continue
            mm = re.search(r'Lcom/zhuanzhuan/sign/SignUtil;->(\w+)', out)
            if mm:
                hits.setdefault((cname, m.get_name(), mm.group(1)), set()).add(out.strip())
print('total invoke instructions:', n_invoke)
for (c, mm, t), outs in sorted(hits.items()):
    print('== %s::%s -> SignUtil.%s' % (c, mm, t))
    for o in sorted(outs)[:4]:
        print('      ', o[:160])