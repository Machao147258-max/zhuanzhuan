#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dump BuyViewModel.showSuggestions 完整指令"""
import logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX

d = DEX(open(r"F:\apk逆向,测试\转转\dex\classes10.dex", "rb").read())
TARGET = "Lcom/zhuanzhuan/search/v3/seachtype/buy/BuyViewModel;"

for cls in d.get_classes():
    if cls.get_name() != TARGET:
        continue
    for meth in cls.get_methods():
        if meth.get_name() == 'showSuggestions':
            code = meth.get_code()
            print("== showSuggestions (ins=%d regs=%d) ==" % (code.get_ins_size(), code.get_registers_size()))
            for ins in code.get_bc().get_instructions():
                try:
                    print("%s | %s" % (ins.get_name(), ins.get_output()))
                except Exception:
                    print(ins.get_name())
print("done")