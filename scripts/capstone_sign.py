import sys, io, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB, CS_GRP_CALL, CS_GRP_JUMP
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\zz_so\libsignLib.so'
data = open(SO, 'rb').read()
# sections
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
text = None
for s in sects:
    if sname(s[0]) == '.text':
        text = s
        break
t_off, t_addr, t_size = text[4], text[3], text[5]
print(f'.text off={t_off:#x} addr={t_addr:#x} size={t_size:#x}')

# Is code Thumb? check first bytes of getSign area: ARM mode if little-endian words not 0x B4/B5 (thumb push)
# getSign at 0x817d -> file off 0x817d
md_arm = Cs(CS_ARCH_ARM, CS_MODE_ARM)
md_arm.detail = True
md_th = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md_th.detail = True

def dis_region(vaddr_start, vaddr_end, label):
    off = vaddr_start - t_addr + t_off
    end = vaddr_end - t_addr + t_off
    code = data[off:end]
    # try ARM first
    print(f'\n===== {label} @ {vaddr_start:#x} =====')
    insns = list(md_arm.disasm(code, vaddr_start))
    print(f'({len(insns)} ARM insns)')
    for i in insns:
        fl = ''
        if i.group(CS_GRP_CALL): fl = '  <-- CALL'
        elif i.group(CS_GRP_JUMP): fl = '  <-- JMP'
        print(f'  {i.address:#010x}  {i.mnemonic:8s} {i.op_str}{fl}')
    return insns

# getSign
dis_region(0x817d, 0x84ff, 'Java_com_zhuanzhuan_sign_SignUtil_getSign')