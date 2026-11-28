# -*- coding: utf-8 -*-
"""androguard 4.1.4：找所有调用 com/zhuanzhuan/sign/SignUtil 方法的调用者"""
import sys, os
from androguard.core.dex import DEX

TGT = 'Lcom/zhuanzhuan/sign/SignUtil;'

def scan(path):
    vm = DEX(open(path, 'rb').read())
    callers = {}
    n = 0
    for cls in vm.get_classes():
        cname = cls.get_name()
        for m in cls.get_methods():
            code = m.get_code()
            if not code:
                continue
            bc = code.get_bc()
            for ins in bc.get_instructions():
                nm = ins.get_name()
                if not (nm.startswith('invoke')):
                    continue
                try:
                    ref = ins.get_ref()
                except Exception:
                    continue
                # ref 形态：4.1.4 中通常是 (class_name, method_name, descriptor) 或 MethodItem
                if isinstance(ref, tuple) and len(ref) >= 2:
                    rc, rn = ref[0], ref[1]
                else:
                    rc = getattr(ref, 'get_class_name', lambda: '')()
                    rn = getattr(ref, 'get_name', lambda: '')()
                if rc == TGT:
                    callers.setdefault((cname, m.get_name()), set()).add(rn)
            n += 1
    return callers

for f in sys.argv[1:]:
    callers = scan(f)
    print('==', os.path.basename(f), 'callers:', len(callers))
    for (c, m), t in sorted(callers.items()):
        print('   %s::%s  calls %s' % (c, m, sorted(t)))