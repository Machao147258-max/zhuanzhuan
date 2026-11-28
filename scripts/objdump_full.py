import subprocess, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
# objdump full disasm of .text
r = subprocess.run(['objdump', '-d', '--start-address=0x77cc', '--stop-address=0x12edc', SO], capture_output=True, text=True)
out = r.stdout
open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\sign_disasm.txt', 'w', encoding='utf-8', errors='replace').write(out)
print('disasm len:', len(out), 'returncode:', r.returncode)
print(out[:500])