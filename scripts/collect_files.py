# -*- coding: utf-8 -*-
"""归拢散落工作文件到会话工作目录（copy 保留源）"""
import os, shutil, sys

WD = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
FZ = r'F:\apk逆向,测试\转转'
DECK = r'C:\Users\20751\Desktop\cyberstrikeai'

def copy_if(src, dst):
    if not os.path.exists(src):
        print('  [MISS]', src)
        return 0
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        print('  [OK]', os.path.relpath(dst, WD), '<-', src)
        return 1
    except Exception as e:
        print('  [ERR]', src, e)
        return 0

total = 0
print('== scripts ==')
for f in sorted(os.listdir(os.path.join(FZ, 'scripts'))):
    p = os.path.join(FZ, 'scripts', f)
    if os.path.isfile(p) and f.endswith(('.py', '.txt')):
        total += copy_if(p, os.path.join(WD, 'scripts', f))

print('== native 关键库(与 bins 重名则跳过) ==')
for f in sorted(os.listdir(os.path.join(FZ, 'native'))):
    p = os.path.join(FZ, 'native', f)
    if os.path.isfile(p):
        total += copy_if(p, os.path.join(WD, 'native', f))

print('== unidbg ==')
for f in sorted(os.listdir(os.path.join(FZ, 'unidbg'))):
    p = os.path.join(FZ, 'unidbg', f)
    if os.path.isfile(p):
        total += copy_if(p, os.path.join(WD, 'unidbg', f))

print('== report ==')
for f in sorted(os.listdir(os.path.join(FZ, 'report'))):
    p = os.path.join(FZ, 'report', f)
    if os.path.isfile(p) and f.endswith('.md'):
        total += copy_if(p, os.path.join(WD, 'reports', f))

print('== dexstrings (小文件) ==')
for f in ['paths.txt','urls.txt','domains.txt','ips.txt','secrets.txt']:
    p = os.path.join(FZ, 'dexstrings', f)
    total += copy_if(p, os.path.join(WD, 'dexstrings', f))

print('== 根目录报告 ==')
total += copy_if(os.path.join(FZ, 'REPORT_逆向分析.md'), os.path.join(WD, 'reports', 'REPORT_逆向分析.md'))

print('== 桌面 cyberstrikeai 根散落 ==')
for f in ['probe_content_sign.py', 'so_resp_normal.html', 'so_resp_quote1.html', 'so_resp_quote2.html', 'so_resp_quote_cn.html']:
    p = os.path.join(DECK, f)
    if os.path.isfile(p):
        total += copy_if(p, os.path.join(WD, 'tmp', f))

print('TOTAL copied:', total)