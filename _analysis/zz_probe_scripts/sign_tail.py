# -*- coding: utf-8 -*-
"""还原 getSign 尾部（9字节后缀字面量 + getMD5 目标函数）。"""
import sys, struct
from elftools.elf.elffile import ELFFile

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"

_F = open(SO, 'rb')
def load():
    return ELFFile(_F)

def va_to_file(elf, va):
    for seg in elf.iter_segments():
        if seg['p_type'] == 'PT_LOAD':
            s, e = seg['p_vaddr'], seg['p_vaddr'] + seg['p_filesz']
            if s <= va < e:
                return seg['p_offset'] + (va - s)
    return None

def read_bytes(elf, va, n):
    off = va_to_file(elf, va)
    if off is None:
        return None
    with open(SO, 'rb') as f:
        f.seek(off)
        return f.read(n)

# 反汇编 Thumb-2（小工具：仅用于观察字面量池，不关心完整性）
def disasm_thumb2(data, va):
    lines = []
    i = 0
    while i + 1 < len(data):
        hw = struct.unpack_from('<H', data, i)[0]
        if (hw & 0xE000) == 0xE000 and (hw & 0xF800) != 0xF800:
            # 32位 Thumb-2
            if i + 3 < len(data):
                ins = struct.unpack_from('<I', data, i)[0]
                op = ins & 0xFFFF
                # 简化识别：ldr.w literal
                if (ins >> 16) & 0xF000 == 0xF000 and op & 0xF800 == 0xF8D0:
                    pass
                win = 4
            else:
                win = 2
        elif hw & 0xF800 == 0xF800:
            # 32位（bl/blx等）
            if i + 3 < len(data):
                ins = struct.unpack_from('<I', data, i)[0]
                # 常数据池 ldr.w literal: 1111 1000 1101 0000 ... 
                if ins & 0xFFF0F000 == 0xF8D0F000:
                    imm12 = (ins >> 16) & 0xFFF
                    rt = ins & 0xF
                    lines.append(f"{va+i:08x}: ldr.w r{rt}, [pc, #{imm12}]")
                elif ins & 0xFFF0F000 == 0xF8DFF000:
                    imm12 = (ins >> 16) & 0xFFF
                    rt = ins & 0xF
                    lines.append(f"{va+i:08x}: ldr.w r{rt}, [pc, #{imm12}]")
                else:
                    lines.append(f"{va+i:08x}: .word {ins:08x}")
                win = 4
            else:
                win = 2
        else:
            # 16位
            it = hw & 0xFF00
            if it >> 12 == 0x4 and (hw >> 8) & 0xF == 0x1:  # ldr Rt,[pc,#imm]
                rt = (hw >> 8) & 0x7
                imm = (hw & 0xFF) * 4
                lines.append(f"{va+i:08x}: ldr r{rt}, [pc, #{imm}]")
            elif it == 0xBF00:
                lines.append(f"{va+i:08x}: nop")
            else:
                lines.append(f"{va+i:08x}: .hword {hw:04x}")
            win = 2
        i += win
    return lines

def main():
    elf = load()
    # 1) getSign 尾段 0x817c-0x8340
    data = read_bytes(elf, 0x817c, 0x340)
    print("== getSign raw (0x817c-0x84bc) ==")
    print(data.hex())
    print("\n-- disasm thumb2 (annotated pool) --")
    for ln in disasm_thumb2(data, 0x817c):
        print(ln)

    # 2) 解析 0x8194 ldr r1,[pc,#0x158] pool 值
    pool_va = (0x8194 + 4) & ~3  # thumb liter pool addr
    pool_va = (0x8194 + 4) & ~3
    # 实际 thumb: addr = align4(pc) + imm, pc = insn+4
    pc_lit = 0x8194 + 4
    pool = (pc_lit & ~3) + 0x158
    v = struct.unpack('<I', read_bytes(elf, pool, 4))[0]
    print(f"\n[0x8194] ldr r1,[pc,#0x158] -> pool@{pool:08x} = {v:#010x} (0x{v:x})")
    # add r1, pc @0x8196: r1 += (0x8196+4) & ~3
    base = (0x8196 + 4) & ~3
    r1 = (v + base) & 0xFFFFFFFF
    print(f"[0x8196] add r1,pc -> r1 = {v:#x} + {base:#x} = {r1:#010x}")
    # 0x8198 ldr r1,[r1]; 0x819a ldr r1,[r1]
    v2 = struct.unpack('<I', read_bytes(elf, r1, 4))[0]
    print(f"[0x8198] ldr r1,[r1] -> [{r1:08x}] = {v2:#010x}")
    try:
        v3 = struct.unpack('<I', read_bytes(elf, v2, 4))[0]
        print(f"[0x819a] ldr r1,[r1] -> [{v2:08x}] = {v3:#010x}")
        v3s = read_bytes(elf, v2, 64)
        if v3s is not None:
            print(f"  bytes @{v2:08x}: {v3s.hex()} | ascii={repr(v3s[:40])}")
    except Exception as ex:
        print("  err:", ex)

    # 3) 0x8282 ldr r0,[pc,#0x70] pool
    pc_lit2 = 0x8282 + 4
    pool2 = (pc_lit2 & ~3) + 0x70
    v4 = struct.unpack('<I', read_bytes(elf, pool2, 4))[0]
    print(f"\n[0x8282] ldr r0,[pc,#0x70] -> pool@{pool2:08x} = {v4:#010x}")
    base2 = (0x8284 + 4) & ~3
    r0 = (v4 + base2) & 0xFFFFFFFF
    print(f"[0x8284] add r0,pc -> r0 = {v4:#x} + {base2:#x} = {r0:#010x}")
    nine = read_bytes(elf, r0, 16)
    if nine is not None:
        print(f"9-byte suffix @{r0:08x}: {nine.hex()}")
        print(f"  ascii: {repr(nine)}")
    else:
        print(f"  read fail @{r0:08x}, try as raw file offset: {r0 - 0x1000}")

    # 4) getMD5: 0x7430 PLT stub 目标
    got = None
    # PLT stub 0x7430 结构: add ip,pc,#0,12 / ldr pc,[ip,#imm]!
    stub = read_bytes(elf, 0x7430, 16)
    print(f"\n== stub @0x7430 raw: {stub.hex()} ==")
    # 解析: 第一条 add ip, pc, #imm12*4 (ARM 模式)
    w0, w1 = struct.unpack_from('<II', stub, 0)
    # add ip, pc, #0x... => 编码 E24FC000 | imm
    imm = w0 & 0xFFFF
    ip = (0x7430 + 8 + imm) & 0xFFFFFFFF
    got_off = w1 & 0xFFF
    got_addr = (ip + got_off) & 0xFFFFFFFF
    got_val = struct.unpack('<I', read_bytes(elf, got_addr, 4))[0]
    print(f"add ip,pc -> ip={ip:#x}; ldr pc,[ip,#{got_off}] -> got@{got_addr:08x} = {got_val:#010x}")
    # got 值可能是相对 GOT 基址的偏移（PIE），解析为 .text 内地址
    for seg in elf.iter_segments():
        if seg['p_type'] == 'PT_LOAD' and (seg['p_flags'] & 1):
            s, e = seg['p_vaddr'], seg['p_vaddr'] + seg['p_filesz']
            if s <= got_val < e:
                print(f"got_val in .text? {got_val:#x} in [{s:#x},{e:#x})")
                break
    # 检查 got_val 是否为可执行段地址或 GOT 表索引
    print(f"  -> maybe func VA = {got_val:#x}")

    # 5) 确认 d.sym 中 getMD5 相关名字
    for sec in elf.iter_sections():
        if sec['sh_type'] == 'SHT_DYNSYM':
            for sym in sec.iter_symbols():
                n = sym.name
                if n and ('getMD5' in n or 'MD5' in n or 'zz' in n.lower() or 'sign' in n.lower()):
                    print(f"  dynsym: {sym['st_value']:#x} {n} size={sym['st_size']}")

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    main()