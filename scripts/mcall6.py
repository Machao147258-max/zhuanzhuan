# -*- coding: utf-8 -*-
"""1) classes10 SignUtil 方法 access flags（确认 native）
2) classes6 中引用 SignUtil 类型（方法调用/字段访问）的类与方法"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

print('=== classes10 SignUtil 方法 ===')
vm = DEX(open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes10.dex', 'rb').read())
for cls in vm.get_classes():
    if cls.get_name() == 'Lcom/zhuanzhuan/sign/SignUtil;':
        for m in cls.get_methods():
            fl = m.get_access_flags()
            print('   %s %s native=%s flags=0x%x' % (m.get_name(), m.get_descriptor(), bool(fl & 0x100), fl))

print('=== classes6 引用 SignUtil 的方法 ===')
vm2 = DEX(open(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes6.dex', 'rb').read())
TGT = 'Lcom/zhuanzhuan/sign/SignUtil;'
hits = {}
for cls in vm2.get_classes():
    cname = cls.get_name()
    for m in cls.get_methods():
        code = m.get_code()
        if not code:
            continue
        bc = code.get_bc()
        for ins in bc.get_instructions():
            nm = ins.get_name()
            if not (nm.startswith('invoke') or nm.startswith('sget') or nm.startswith('sput')):
                continue
            try:
                ref = ins.get_ref()
            except Exception:
                continue
            rc = ref[0] if isinstance(ref, tuple) and len(ref) > 0 else ''
            rn = ref[1] if isinstance(ref, tuple) and len(ref) > 1 else ''
            if rc == TGT:
                hits.setdefault((cname, m.get_name()), set()).add('%s %s' % (nm, rn))
for (c, m), ops in sorted(hits.items()):
    print('   %s::%s' % (c, m))
    for o in sorted(ops):
        print('        ', o)