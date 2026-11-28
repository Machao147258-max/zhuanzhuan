# -*- coding: utf-8 -*-
"""Qiling 拟真 libmsaoaidsec.so：跑 init_array + hook 文件访问类 syscall，
实证初始化阶段是否访问 /proc/self/maps、/proc/self/status 等反调试/Frida 检测路径。"""
import os, struct, sys

SO = r'F:\apk逆向,测试\转转\native\libmsaoaidsec.so'
ROOTFS = r'F:\apk逆向,测试\转转\rootfs'

from qiling import Qiling
from qiling.const import QL_OS, QL_ARCH, QL_VERBOSE
from qiling.os.const import *

INIT_FUNCS = [0x547d, 0x54b9, 0x54c9]  # init_array 三个构造函数

# 访问记录
events = []
import re

def rstr(ql, p, n=128):
    try:
        b = ql.mem.read(p, n)
        i = b.find(b'\x00')
        if i < 0: i = n
        return b[:i].decode('utf-8', 'replace')
    except Exception:
        return '<?>'

def hook_open(ql, argnum, p):
    path = rstr(ql, p)
    events.append(('open', path))
    print('[open]', path)

def hook_openat(ql, argnum, dirfd, p, flags, mode):
    path = rstr(ql, p)
    events.append(('openat', path))
    print('[openat] dirfd=%d %s' % (dirfd, path))

def hook_stat(ql, argnum, p):
    path = rstr(ql, p)
    events.append(('stat', path))
    print('[stat]', path)

def hook_access(ql, argnum, p, mode):
    path = rstr(ql, p)
    events.append(('access', path))
    print('[access]', path)

def hook_read(ql, argnum, fd, buf, count):
    events.append(('read', fd, count))
    # 不打印内容，仅记录

def main():
    ql = Qiling([SO], rootfs=ROOTFS, archtype=QL_ARCH.ARM, ostype=QL_OS.LINUX,
                verbose=QL_VERBOSE.DEBUG)
    print('[+] loaded, load_address=0x%x' % (ql.loader.load_address or 0))
    base = ql.loader.load_address or 0

    # hook 文件访问 syscall（ARM32 syscall 号）
    # open=5 openat=322 stat=106 access=33 read=3
    try:
        ql.os.set_syscall('openat', hook_openat)
    except Exception as e:
        print('set_syscall openat failed:', e)
    try:
        ql.os.set_syscall('open', hook_open)
    except Exception as e:
        print('set_syscall open failed:', e)

    # 手动执行 init_array 构造函数（Qiling 自动执行部分可能已发生）
    for f in INIT_FUNCS:
        fn = base + (f & ~1)
        print('[+] running constructor 0x%x' % f)
        try:
            ql.run( fn, fn + 0x2000, timeout=5000000)
        except Exception as ex:
            print('   ctor err:', ex)

    print('--- events ---')
    for e in events:
        print(e)
    ql.close()

if __name__ == '__main__':
    main()
