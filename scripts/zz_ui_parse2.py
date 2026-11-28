# -*- coding: utf-8 -*-
"""parse ui.xml: all nodes with non-empty text or desc, plus activity name"""
import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
xml = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\ui.xml'
data = open(xml, encoding='utf-8').read()
nodes = re.findall(r'<node[^>]*>', data)
print('nodes:', len(nodes))
n_text = 0
for n in nodes:
    text = re.search(r'text="([^"]*)"', n)
    desc = re.search(r'content-desc="([^"]*)"', n)
    cls = re.search(r'class="([^"]*)"', n)
    t = text.group(1) if text else ''
    d = desc.group(1) if desc else ''
    c = cls.group(1) if cls else ''
    if t or d:
        n_text += 1
        print('TXT=%r DESC=%r CLS=%s' % (t[:60], d[:60], c.split('.')[-1]))
print('text nodes:', n_text)