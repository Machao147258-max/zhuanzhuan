#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""提取关键方法体：SearchRequest.url(), SearchRequestManager.h(), 及 r() 完整链"""
import re, io

def read_java(path):
    with io.open(path, 'r', encoding='utf-8', errors='replace') as f:
        return f.read()

def extract_method(src, name):
    # 简单提取: 找 name( 方法定义到下一个同级 }
    lines = src.split('\n')
    for i, ln in enumerate(lines):
        if re.search(r'(private|public|protected)\s+[\w<>\[\],\. ]*%s\s*\(' % re.escape(name), ln):
            depth = 0
            out = []
            for j in range(i, len(lines)):
                out.append(lines[j])
                depth += lines[j].count('{') - lines[j].count('}')
                if depth <= 0 and j > i:
                    return '\n'.join(out)
    return None

# 1. SearchRequest.url()
src = read_java(r"F:\apk逆向,测试\转转\_analysis\jadx_api\sources\com\zhuanzhuan\searchresult\request\SearchRequest.java")
m = extract_method(src, 'url')
print("=== SearchRequest.url() ===")
print(m if m else "NOT FOUND")

# 2. SearchRequestManager h()
src2 = read_java(r"F:\apk逆向,测试\转转\_analysis\jadx_api\sources\i\r0\g1\h\h\activity\g.java")
for nm in ('h', 'j', 'o', 'q', 'r'):
    m = extract_method(src2, nm)
    if m and len(m) < 6000:
        print("\n=== g.%s() ===" % nm)
        print(m[:2500])
print("done")