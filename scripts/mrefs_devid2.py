# -*- coding: utf-8 -*-
import glob, os, logging
logging.disable(logging.CRITICAL)
from androguard.core.dex import DEX
OUT = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
# 1) 定位 DeviceUtil 接口实现者 + getDeviceId 方法定义 + Li/r0/m1/c/x 定义
for dexpath in sorted(glob.glob(r'F:\apk逆向,测试\转转\_analysis\dex_all\classes*.dex')):
    try:
        vm = DEX(open(dexpath, 'rb').read())
    except Exception as e:
        print(os.path.basename(dexpath), 'OPEN_ERR', e); continue
    for cls in vm.get_classes():
        n = cls.get_name()
        tag = ''
        if n == 'Li/r0/m1/c/x;':
            tag = 'PROVIDER'
        if n == 'Lcom/zhuanzhuan/util/interf/DeviceUtil;':
            tag = 'IFACE'
        if n and n.count('/') >= 5 and not tag:
            continue
        if tag:
            print(os.path.basename(dexpath), tag, n)
        for m in cls.get_methods():
            if m.get_name() == 'getDeviceId':
                print(os.path.basename(dexpath), 'getDeviceId IN', n, m.get_descriptor())
            if n == 'Li/r0/m1/c/x;' and m.get_name() == 'g':
                print(os.path.basename(dexpath), 'provider.g()', m.get_descriptor())