import struct, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
data = open(SO, 'rb').read()
# ELF32 little endian
assert data[:4] == b'\x7fELF'
e_shoff = struct.unpack_from('<I', data, 0x20)[0]
e_shentsize = struct.unpack_from('<H', data, 0x2e)[0]
e_shnum = struct.unpack_from('<H', data, 0x30)[0]
e_shstrndx = struct.unpack_from('<H', data, 0x32)[0]
sects = []
for i in range(e_shnum):
    off = e_shoff + i * e_shentsize
    sh = struct.unpack_from('<IIIIIIIIII', data, off)
    sects.append(sh)
shstr = sects[e_shstrndx]
shstr_data = data[shstr[4]: shstr[4]+shstr[5]]
def sname(i):
    if i == 0: return ''
    e = shstr_data.find(b'\0', i)
    return shstr_data[i:e].decode()
names = {i: sname(s[0]) for i, s in enumerate(sects)}
for i, s in enumerate(sects):
    print(f'{i:2d} {names[i]:20s} type={s[1]:08x} off={s[4]:08x} size={s[5]:08x} addr={s[8]:08x} link={s[6]} info={s[7]}')
