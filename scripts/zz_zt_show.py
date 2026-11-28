# -*- coding: utf-8 -*-
"""pull & display zhitong captured traffic"""
import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ADB = r'D:\androidsdk\Sdk\platform-tools\adb.exe'
SER = '127.0.0.1:16416'
WS = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
r = subprocess.run([ADB, '-s', SER, 'pull', '/data/local/tmp/lsp_universal/logs/net.unitepower.zhitong_captured.txt', WS + r'\zz_zt_captured.txt'], capture_output=True, timeout=60)
print(r.stdout.decode('utf-8', errors='replace'), r.stderr.decode('utf-8', errors='replace'))
txt = open(WS + r'\zz_zt_captured.txt', encoding='utf-8', errors='replace').read()
print('len:', len(txt))
print(txt)