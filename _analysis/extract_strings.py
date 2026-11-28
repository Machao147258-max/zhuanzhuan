#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract printable ASCII + UTF-16LE strings from a binary, write to file."""
import sys, re, os

def ascii_strings(data, minlen=5):
    pat = re.compile(rb'[\x20-\x7e]{%d,}' % minlen)
    return [m.group().decode('ascii', 'replace') for m in pat.finditer(data)]

def utf16_strings(data, minlen=4):
    out = []
    pat = re.compile(rb'(?:[\x20-\x7e]\x00){%d,}' % minlen)
    for m in pat.finditer(data):
        try:
            out.append(m.group().decode('utf-16le', 'replace'))
        except Exception:
            pass
    return out

def main():
    src = sys.argv[1]
    dst = sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else 'a'
    minlen = int(sys.argv[4]) if len(sys.argv) > 4 else 5
    with open(src, 'rb') as f:
        data = f.read()
    res = []
    if mode in ('a', 'both'):
        res += ascii_strings(data, minlen)
    if mode in ('u', 'both'):
        res += utf16_strings(data, minlen)
    with open(dst, 'w', encoding='utf-8', errors='replace') as f:
        f.write('\n'.join(res))
    print('src=%s size=%d strings=%d -> %s' % (src, len(data), len(res), dst))

if __name__ == '__main__':
    main()
