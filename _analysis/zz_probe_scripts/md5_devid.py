# -*- coding: utf-8 -*-
"""反汇编 getMD5(0x8120) / getDevID(0x814c) / 0x12dbc 分派目标，并 dump 签名门禁字符串区。"""
import sys, struct
from elftools.elf.elffile import ELFFile

SO = r"C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\0bdb043e-bf1c-4d7d-b84a-6f8fed9d14d6\libsignLib.so"
_F = open(SO, 'rb')
elf = ELFFile(_F)

def va_to_file(va):
    for seg in elf.iter_segments():
        if seg['p_type'] == 'PT_LOAD':
            s, e = seg['p_vaddr'], seg['p_vaddr'] + seg['p_filesz']
            if s <= va < e:
                return seg['p_offset'] + (va - s)
    return None

def read_bytes(va, n):
    off = va_to_file(va)
    if off is None:
        return None
    _F.seek(off)
    return _F.read(n)

def fmt(va, n):
    b = read_bytes(va, n)
    if b is None:
        return f"<unmapped {va:#x}>"
    return b.hex(' ') + "  | " + repr(b)

# 简单 Thumb 反汇编（含 16/32 位混合），仅用于分析小函数
def disasm(va, n):
    b = read_bytes(va, n)
    out = []
    i = 0
    pc = va
    while i + 1 < len(b):
        hw = struct.unpack_from('<H', b, i)[0]
        ins32 = None
        if (hw & 0xE000) == 0xE000 and (hw & 0xF800) != 0xF800:
            if i + 3 < len(b):
                ins32 = struct.unpack_from('<I', b, i)[0]
        elif (hw & 0xF800) == 0xF800:
            if i + 3 < len(b):
                ins32 = struct.unpack_from('<I', b, i)[0]
        if ins32 is not None:
            # 尝试解析常见 32 位
            imm32 = ins32 & 0xFFFF
            op = (ins32 >> 16) & 0xFFFF
            desc = f".word {ins32:08x}"
            if (imm32 >> 11) == 0x1E:  # tbb/tbh 等
                pass
            elif (imm32 & 0xFFF0) == 0xF8D0:  # ldr.w rt,[rn,#imm]
                rt = imm32 & 0xF
                rn = (op >> 4) & 0xF
                imm = (op & 0xFFF)
                desc = f"ldr.w r{rt}, [r{rn}, #{imm}]"
            elif (imm32 & 0xFFF0) == 0xF840:  # str.w
                rt = imm32 & 0xF
                rn = (op >> 4) & 0xF
                imm = (op & 0xFFF)
                desc = f"str.w r{rt}, [r{rn}, #{imm}]"
            elif (imm32 & 0xF800) == 0xF000 and ((op >> 10) & 0x3) == 0:  # add.w
                rd = (op >> 8) & 0xF
                rn = (op >> 4) & 0xF
                imm3 = (op >> 12) & 0x7
                i8 = imm32 & 0xFF
                desc = f"add.w r{rd}, r{rn}, #{imm3*256+i8}"
            elif (imm32 & 0xF800) == 0xEB00:  # add.w reg
                rd = (op >> 8) & 0xF
                rn = (op >> 4) & 0xF
                rm = imm32 & 0xF
                desc = f"add.w r{rd}, r{rn}, r{rm}"
            elif (imm32 & 0xF800) == 0xEBC0 or (imm32 & 0xF800) == 0xEBA0:  # sub.w
                rd = (op >> 8) & 0xF
                rn = (op >> 4) & 0xF
                rm = imm32 & 0xF
                desc = f"sub.w r{rd}, r{rn}, r{rm}"
            elif (imm32 & 0xFF00) == 0xF000 and op & 0x8000:  # bl
                desc = "bl (32)"
            elif (imm32 & 0xFF00) == 0xF000 and (op & 0x8000) == 0:  # b.w сond?
                desc = "b.w (32)"
            elif (imm32 & 0xFFF0) == 0xF8D8 or (imm32 & 0xFFF0) == 0xF8C8:  # ldrd
                desc = "ldrd/ldr.w post"
            out.append(f"{pc+i:08x}: {desc}")
            i += 4
        else:
            t = hw & 0xF800
            desc = f".hword {hw:04x}"
            if t == 0x4800:  # ldr Rt,[pc,#imm]
                rt = (hw >> 8) & 0x7
                imm = (hw & 0xFF) * 4
                desc = f"ldr r{rt}, [pc, #{imm}]"
            elif t == 0x2000:
                rd = (hw >> 8) & 0x7
                imm = hw & 0xFF
                desc = f"movs r{rd}, #{imm}"
            elif t == 0x4600:
                rd = ((hw >> 4) & 0x8) | ((hw >> 4) & 0x7)
                rm = ((hw >> 3) & 0x8) | (hw & 0x7)
                desc = f"mov r{rd}, r{rm}"
            elif t == 0x4400:  # add rd,rm (high)
                rd = ((hw >> 4) & 0x8) | ((hw >> 4) & 0x7)
                rm = ((hw >> 3) & 0x8) | (hw & 0x7)
                desc = f"add r{rd}, r{rm}"
            elif (hw & 0xFF00) == 0xBF00:
                desc = "nop" if hw == 0xbf00 else ".hword"
            elif (hw & 0xF800) == 0xB400:  # push
                desc = f"push {{{hw & 0xFF:x}}}"
            elif (hw & 0xF800) == 0xBC00:
                desc = f"pop {{{hw & 0xFF:x}}}"
            elif (hw & 0xF800) == 0x9000:  # str
                rt = (hw >> 8) & 0x7
                off = (hw & 0xFF) * 4
                desc = f"str r{rt}, [sp, #{off}]"
            elif (hw & 0xF800) == 0xC000:  # ldm/stm
                desc = f"ldmia/stmia"
            elif (hw & 0xF800) == 0xB000:  # add sp
                desc = f"add sp, #{((hw & 0x7F)*4)}"
            elif (hw & 0xF800) == 0xD000:  # b cond
                cond = (hw >> 8) & 0xF
                off = hw & 0xFF
                if off & 0x80: off -= 0x100
                target = (pc + i + 4 + off * 2) & 0xFFFFFFFF
                desc = f"b{cond} {target:08x}"
            elif (hw & 0xF800) == 0xE000:  # b uncond
                off = hw & 0x7FF
                if off & 0x400: off -= 0x800
                target = (pc + i + 4 + off * 2) & 0xFFFFFFFF
                desc = f"b {target:08x}"
            elif hw == 0x4770:
                desc = "bx lr"
            elif hw == 0xbd00 | (hw & 0xf800) in (0xbd00,):
                desc = "pop {...}"
            out.append(f"{pc+i:08x}: {desc}")
            i += 2
    return out

print("== getMD5 @0x8120 (44B) ==")
for ln in disasm(0x8120, 64):
    print(ln)

print("\n== getDevID @0x814c ==")
for ln in disasm(0x814c, 64):
    print(ln)

print("\n== 0x12dbc 分派目标 (first 48 bytes) ==")
print(fmt(0x12dbc, 48))
for ln in disasm(0x12dbc, 48):
    print(ln)

# dump 签名门禁字符串区 0x14b40
print("\n== rodata 0x14b20-0x14b80 ==")
print(fmt(0x14b20, 96))

# 再看 pool 0x82f4 已被确认 0xccd8 -> 0x14f60 = 'smiletozz'
print("\n== 0x14f40-0x14f90 ==")
print(fmt(0x14f40, 80))

# 确认 getSign 入口处 0x817c 开头几条指令
print("\n== getSign @0x817c head ==")
for ln in disasm(0x817c, 32):
    print(ln)