import sys, io, struct
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
data = open(SO, 'rb').read()

dynsym_off, dynsym_size = 0x1f0, 0x1690
dynstr_off = 0x1880
dynstr = data[dynstr_off:]
def dstr(off):
    e = dynstr.find(b'\0', off)
    return dynstr[off:e].decode(errors='replace')

def dynsym_name(i):
    st_name, = struct.unpack_from('<I', data, dynsym_off + i*16)
    return dstr(st_name)

# .rel.plt: addr 0x7010 size 0x310 (98 entries, 8 bytes each)
rel_plt_off, rel_plt_addr, rel_plt_size = 0x7010, 0x7010, 0x310
print('=== .rel.plt -> PLT slot mapping ===')
plt_map = {}   # plt_addr -> symbol
for i in range(rel_plt_size // 8):
    r_offset, r_info = struct.unpack_from('<II', data, rel_plt_off + i*8)
    sym = r_info >> 8
    typ = r_info & 0xff
    nm = dynsym_name(sym) if sym else '?'
    plt_addr = 0x7330 + i*16
    plt_map[plt_addr] = nm
    print(f'  rel#{i:2d} plt@{plt_addr:#06x} got@{r_offset:#x} type={typ} {nm}')

# annotate disasm of getSign + get_app_sign_sha1 with plt names
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
text = (0x77cc, 0x77cc, 0x77cc, 0x77cc, 0x77cc, 0x77cc, 0x77cc, 0x77cc, 0x77cc, 0x77cc)  # placeholder
# recompute sections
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
secs = {sname(s[0]): s for s in sects}
def addr_to_off(addr):
    for nm, s in secs.items():
        if s[3] <= addr < s[3]+s[5]:
            return s[4] + (addr - s[3]), nm
    return None, ''
t = secs['.text']
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)

def disasm_named(start, size, label):
    off, _ = addr_to_off(start)
    code = data[off:off+size]
    print(f'\n===== {label} @ {start:#x} =====')
    for i in md.disasm(code, start):
        op = i.op_str
        if i.mnemonic == 'blx' or i.mnemonic == 'bl':
            try:
                tgt = int(op, 16)
                if tgt in plt_map:
                    op += f'   ; {plt_map[tgt]}'
            except ValueError:
                pass
        print(f'  {i.address:#08x}  {i.mnemonic:8s} {op}')

disasm_named(0x817c, 380, 'Java_com_zhuanzhuan_sign_SignUtil_getSign')
disasm_named(0x7a34, 1164, 'get_app_sign_sha1')

# dump rodata strings
ro = secs['.rodata']
rd = data[ro[4]:ro[4]+ro[5]]
print('\n=== .rodata strings (len>=4, printable) ===')
import re
for m in re.finditer(rb'[\x20-\x7e]{4,}', rd):
    s = m.group().decode(errors='replace')
    a = ro[3] + m.start()
    print(f'  {a:#08x}: {s!r}')

# dump data + bss + data.rel.ro
for nm in ('.data', '.bss', '.data.rel.ro', '.got'):
    s = secs[nm]
    print(f'\n=== {nm} addr={s[3]:#x} size={s[5]:#x} ===')
    for off in range(s[5]):
        b = data[s[4]+off] if s[4]+off < len(data) else 0
    raw = data[s[4]:s[4]+min(s[5], 256)]
    # hexdump first 256
    for k in range(0, len(raw), 16):
        hexs = ' '.join(f'{b:02x}' for b in raw[k:k+16])
        asc = ''.join(chr(b) if 0x20 <= b < 0x7f else '.' for b in raw[k:k+16])
        print(f'  {s[3]+k:08x}: {hexs:48s} {asc}')