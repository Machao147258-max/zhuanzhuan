# -*- coding: utf-8 -*-
"""从 urls.txt 聚合转转系接口路径（去重排序）"""
import re

d = open(r'F:\apk逆向,测试\转转\dexstrings\urls.txt', encoding='utf-8', errors='replace').read()
urls = [l.strip() for l in d.splitlines() if l.strip()]
seen, out = set(), []
for u in urls:
    # 去掉每行开头可能的前缀符号（引号、! # $ % & 等字符串池上下文标记）
    u2 = re.sub(r'^[^\w]{0,4}https?://', 'https://', u)
    m = re.match(r'https?://([^/\s]+)([^\s?#]*)(\?[^\s]*)?', u2)
    if not m:
        continue
    host, path = m.group(1), m.group(2)
    if re.search(r'zhuanzhuan\.com|zhuancorp|zhuaninc|zhuanspirit|zhuanzhuan\.58|58cdn|58v5', host, re.I):
        k = (host, path)
        if k in seen:
            continue
        seen.add(k)
        out.append(host + path)
out.sort()
with open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\api_paths.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('total unique:', len(out))
for l in out:
    print(l)