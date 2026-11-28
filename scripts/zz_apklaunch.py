# -*- coding: utf-8 -*-
"""launch apktool decode in background (absolute path)"""
import subprocess, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
DL = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
apk = os.path.join(DL, 'apks', 'com_wuba_zhuanzhuan_0.apk')
outdir = os.path.join(DL, 'apks', 'zz_decode')
os.makedirs(outdir, exist_ok=True)
logf = open(os.path.join(DL, 'apks', 'zz_apktool.log'), 'w', encoding='utf-8')
cmd = ['C:\\tools\\apktool-cli.bat', 'd', '-f', '-o', outdir, apk]
p = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, shell=False)
print('PID', p.pid, 'STARTED', os.path.getsize(apk))