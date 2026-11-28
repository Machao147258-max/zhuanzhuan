import sys, io, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_GRP_CALL, CS_GRP_JUMP
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
data = open(SO, 'rb').read()
e_shoff = struct.unpack_from('<I', data, 0x20)[0]
e_shentsize = struct.unpack_from('<H', data, 0x2e)[0]
e_shnum = struct.unpack_from('<H', data, 0x30)[0]
e_shstrndx = struct.unpack_from('<H', data, 0x32)[0]
sects = [struct.unpack_from('<IIIIIIIIII', data, e_shoff + i*e_shentsize) for i in range(e_shnum)]
shstr = sects[e_shstrndx]
shstr_data = data[shstr[4]:shstr[4]+shstr[5]]
def sname(i):
    if i == 0: return ''
    e = shstr_data.find(b'\0', i)
    return shstr_data[i:e].decode(errors='replace')
text = [s for s in sects if sname(s[0]) == '.text'][0]
t_off, t_addr, t_size = text[4], text[3], text[5]
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.detail = True
# function map from dynsym: name -> (addr & ~1, size)
import subprocess
dynsym_off, dynsym_size = 0x1f0, 0x1690
dynstr = data[0x1880:0x1880+0x186a]
def sname_dyn(off):
    e = dynstr.find(b'\0', off)
    return dynstr[off:e].decode(errors='replace')
fns = {}
for i in range(dynsym_size // 16):
    st_name, st_value, st_size, st_info, st_other, st_shndx = struct.unpack_from('<IIIBBH', data, dynsym_off + i*16)
    if st_shndx == 13 and st_size > 0:  # .text index? use addr range instead
        pass
    if st_shndx != 0 and st_value >= t_addr and st_value < t_addr+t_size and st_size > 0:
        nm = sname_dyn(st_name)
        if 'Java_' in nm or 'getSign' in nm or 'getMD5' in nm or 'toHex' in nm or 'getDevID' in nm or 'getPackage' in nm or 'get_app' in nm or 'toBytes' in nm or 'getDigested' in nm:
            fns[st_value & ~1] = (nm, st_size)
for a in sorted(fns):
    nm, sz = fns[a]
    off = a - t_addr + t_off
    code = data[off:off+sz]
    print(f'\n===== {nm} @ {a:#x} (size {sz}) =====')
    for i in md.disasm(code, a):
        fl = ''
        if i.group(CS_GRP_CALL): fl = ' CALL'
        elif i.group(CS_GRP_JUMP): fl = ' JMP'
        print(f'  {i.address:#010x}  {i.mnemonic:8s} {i.op_str}{fl}')