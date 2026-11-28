import struct, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
data = open(SO, 'rb').read()
dynsym_off, dynsym_size = 0x1f0, 0x1690
dynstr_off, dynstr_size = 0x1880, 0x186a
entsz = 16
dynstr = data[dynstr_off:dynstr_off+dynstr_size]
def sname(off):
    e = dynstr.find(b'\0', off)
    return dynstr[off:e].decode(errors='replace')
print('--- exported (STB_GLOBAL) symbols in .dynsym ---')
for i in range(dynsym_size // entsz):
    st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from('<IIIBBH', data, dynsym_off + i*entsz)
    if st_info >> 4 == 1:  # STB_GLOBAL
        print(f'  {st_value:08x}  size={st_size:5d} {sname(st_name)}')
