# -*- coding: utf-8 -*-
"""编译并运行 unidbg SignEmu5（Python subprocess 驱动，绕开 cmd 逗号问题）"""
import subprocess, shutil, os, sys

UD = r'F:\apk逆向,测试\转转\unidbg'
CP = open(os.path.join(UD, 'classpath.txt'), encoding='utf-8').read().strip()

inp = sys.argv[1] if len(sys.argv) > 1 else 'a=1&b=2'
dev = sys.argv[2] if len(sys.argv) > 2 else 'testdeviceid0123456789'

javac = shutil.which('javac')
java = shutil.which('java')

r = subprocess.run([javac, '-encoding', 'UTF-8', '-cp', CP, '-d',
                    os.path.join(UD, 'classes'),
                    os.path.join(UD, 'SignEmu5.java')],
                   capture_output=True, text=True, errors='replace', timeout=300)
print('=== javac ===')
print(r.stdout[-1500:] if r.stdout else '')
print(r.stderr[-1500:] if r.stderr else '')
if r.returncode != 0:
    print('[x] javac 失败', r.returncode)
    sys.exit(1)
print('[ok] 编译成功')

r = subprocess.run([java, '-cp', CP + ';' + os.path.join(UD, 'classes'),
                    'SignEmu5', inp, dev],
                   capture_output=True, text=True, errors='replace', timeout=600)
print('=== SignEmu5 运行 ===')
out = (r.stdout or '') + '\n' + (r.stderr or '')
print(out[-4000:])
print('[exit]', r.returncode)