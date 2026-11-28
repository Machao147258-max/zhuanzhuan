# -*- coding: utf-8 -*-
"""parse uiautomator xml: print text/class hierarchy of visible nodes"""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
xml = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\ui.xml'
data = open(xml, encoding='utf-8').read()
nodes = re.findall(r'<node[^>]*>', data)
print('nodes:', len(nodes))
for n in nodes:
    text = re.search(r'text="([^"]*)"', n)
    desc = re.search(r'content-desc="([^"]*)"', n)
    cls = re.search(r'class="([^"]*)"', n)
    pkg = re.search(r'package="([^"]*)"', n)
    vis = re.search(r'visible="([^"]*)"', n)
    t = text.group(1) if text else ''
    d = desc.group(1) if desc else ''
    c = cls.group(1) if cls else ''
    p = pkg.group(1) if pkg else ''
    v = vis.group(1) if vis else ''
    if (t or d) and v == 'true':
        print('TXT=%r DESC=%r CLS=%s PKG=%s' % (t, d, c.split('.')[-1], p))