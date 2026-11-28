#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Scan dex files for package markers, count occurrences."""
import os, sys, re, glob

d = sys.argv[1]
needles = [b'com/wuba/zhuanzhuan', b'com/wuba/', b'zhuanzhuan', b'com/tencent', b'reactnative']
print('dex,size,' + ','.join(n.decode() for n in needles))
for f in sorted(glob.glob(os.path.join(d, 'classes*.dex')), key=lambda p: (len(p), p)):
    data = open(f, 'rb').read()
    counts = [data.count(n) for n in needles]
    print('%s,%d,%s' % (os.path.basename(f), len(data), ','.join(str(c) for c in counts)))
