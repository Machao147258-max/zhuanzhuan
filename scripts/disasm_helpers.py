import sys, io, struct, re
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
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
secs = {}
for s in sects:
    secs[sname(s[0])] = s  # name -> (name,type,flags,addr,off,size,...)
def off_to_addr(off):
    for nm, s in secs.items():
        if s[4] <= off < s[4]+s[5]:
            return s[3] + (off - s[4]), nm
    return None, ''
def addr_to_off(addr):
    for nm, s in secs.items():
        if s[3] <= addr < s[3]+s[5]:
            return s[4] + (addr - s[3]), nm
    return None, ''
print('=== sections ===')
for nm, s in sorted(secs.items(), key=lambda x: x[1][3]):
    print(f'{nm:20s} addr={s[3]:#x} off={s[4]:#x} size={s[5]:#x}')

text = secs['.text']
t = data[text[4]:text[4]+text[5]]

def disasm(start_addr, end_addr):
    off, _ = addr_to_off(start_addr)
    code = data[off:off+(end_addr-start_addr)]
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = False
    for i in md.disasm(code, start_addr):
        print(f'  {i.address:#08x}  {i.mnemonic:9s} {i.op_str}')

print('\n=== internal helpers 0x7340-0x7460 ===')
disasm(0x7340, 0x7460)

# resolve pc-relative literal loads
print('\n=== pc-literal targets in helpers ===')
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
code = data[addr_to_off(0x7340)[0]:addr_to_off(0x7460)[0]]
pat = re.compile(r'(\[pc, #(0x[0-9a-fA-F]+)\])')
for i in md.disasm(code, 0x7340):
    m = pat.search(i.op_str)
    if m:
        imm = int(m.group(2), 16)
        # Thumb ldr literal: align pc (addr+4) & ~3
        base = (i.address + 4) & ~3
        target = base + imm
        o, nm = addr_to_off(target)
        if o is not None:
            val = data[o:o+4]
            vint = struct.unpack('<I', val)[0]
            print(f'{i.address:#08x} {i.mnemonic} {i.op_str} -> lit @{target:#x} (in {nm}) value=0x{vint:08x} {val!r}')