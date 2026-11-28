# -*- coding: utf-8 -*-
"""扫描 native 库中的证书固定/PEM/硬编码口令痕迹"""
import glob, os, re
from elftools.elf.elffile import ELFFile

ROOT = r'F:\apk逆向,测试\转转\native'
PATS = [b'BEGIN CERTIFICATE', b'BEGIN RSA', b'BEGIN PRIVATE', b'pin', b'Pin',
        b'sha256/', b'SHA256/', b'ski', b'pubkey']
for f in sorted(glob.glob(os.path.join(ROOT, '**', '*.so'), recursive=True)):
    d = open(f, 'rb').read()
    hits = {}
    for p in PATS:
        c = d.count(p)
        if c:
            hits[p.decode()] = c
    if hits:
        print("%-46s %s" % (os.path.relpath(f, ROOT), hits))
