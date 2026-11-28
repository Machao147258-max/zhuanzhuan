import lzma, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\frida-server-17.11.0-android-x86_64.xz'
dst = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\frida-server-17.11.0-x86_64'
with lzma.open(src) as f:
    data = f.read()
with open(dst, 'wb') as f:
    f.write(data)
print('unpacked', len(data), 'bytes ->', dst)