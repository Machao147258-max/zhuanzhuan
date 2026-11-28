# -*- coding: utf-8 -*-
"""
inject_probe.py — getCipherKey 解码循环「偶数字节抽取」注入验证 (v2)
=================================================================
卡点: un_emu.py 的 EPILOGUE(0xAB4) 无条件 emu_stop, getCipherKey 在
0xc2c blx 0x864(checkSignature) 返回后流程被截断, 0xc5e-0xc74 解码循环从未执行.

方案:
1) 保持 SIG_PTR=LCS_PTR=RODATA_HX -> checkSignature 缓存分支返回 1 (绕过 0xc30 门控)
2) 改造 EPILOGUE: 0xAB4 pop {r4-r7,pc} 弹出值 != 毒值 0xF00DF00D 时, 模拟返回继续执行
   (vals[0..3]->r4-r7, vals[4]&~1 -> PC, 恢复 THUMB 位, SP+=20)
3) hook 0xc5e (解码循环头): 首次进入改写 *(0x400c)=INJECT_BUF
   -> 循环内 0xc66 ldr r6,[r3] 重新读 localSignature 变量 -> ldrb 从注入串取字节
4) 观察: 0xc68(源字节/索引), 0xc6e(dst 写入), 0xc84(dump 解码产物 buf)
5) 双用例验证「偶数字节抽取」:
   - utf16: INJECT_BUF = UTF-16LE 串 (每字符低字节 ASCII / 高字节 0x00), 96 字节
   - ascii: INJECT_BUF = 96 字节纯 ASCII (无 0x00 交错)
   期望: utf16 用例解码产物==低字节拼接出的 ASCII 字母; ascii 用例产物为隔一取一乱序
   -> 证明源串必须为 UTF-16LE 布局, 解码即「取偶数字节」
"""
import sys, struct, os, traceback
sys.path.insert(0, r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19')
import un_emu as U
from unicorn import *
from unicorn.arm_const import *

SO        = U.SO
RODATA_HX = U.RODATA_HX
SIG_PTR   = U.SIG_PTR
LCS_PTR   = U.LCS_PTR
GOT0      = U.GOT0
ENV_TBL   = U.ENV_TBL
ENV_PTR   = U.ENV_PTR
HEAP      = U.HEAP
INPTR     = U.INPTR
OUTBUF    = U.OUTBUF
TRAP_BASE = U.TRAP_BASE

INJECT_BUF = 0x702000
OUTFILE    = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\inject_probe.txt'
RUNLOG     = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\inject_probe_run.txt'

_lines = []


def log(*a):
    _lines.append(' '.join(str(x) for x in a))


def build_utf16_payload():
    """48 字符 UTF-16LE: 低字节 ASCII 字母('A'-'Z' 循环), 高字节 0x00 -> 96 字节"""
    out = bytearray()
    for i in range(48):
        out += chr(ord('A') + (i % 26)).encode('ascii') + b'\x00'
    return bytes(out)


def build_ascii_payload():
    """96 字节纯 ASCII 字母 (无 0x00 交错)"""
    return bytes(ord('A') + (i % 26) for i in range(96))


class ProbeEmu(U.Emu):
    def __init__(self, payload):
        self.payload = payload
        self.injected = False
        self.loop_log = []      # (kind, idx, val, extra)
        self.final_buf = None
        self.final_r1 = None
        self.epi_count = 0
        self.last_exc = None
        super().__init__()

    def on_code(self, uc, addr, size, user):
        try:
            # ---- EPILOGUE 改造: 模拟返回(非毒值) ----
            if addr == 0xAB4:
                sp = uc.reg_read(UC_ARM_REG_SP)
                vals = struct.unpack('<5I', uc.mem_read(sp, 20))
                self.epi_count += 1
                if vals[4] == 0xF00DF00D:
                    r0 = uc.reg_read(UC_ARM_REG_R0)
                    self.loop_log.append(('RET_R0', 0, r0, None))
                    uc.emu_stop()
                    return
                uc.reg_write(UC_ARM_REG_R4, vals[0])
                uc.reg_write(UC_ARM_REG_R5, vals[1])
                uc.reg_write(UC_ARM_REG_R6, vals[2])
                uc.reg_write(UC_ARM_REG_R7, vals[3])
                ret = vals[4]
                uc.reg_write(UC_ARM_REG_SP, sp + 20)
                uc.reg_write(UC_ARM_REG_PC, ret & ~1)
                cpsr = uc.reg_read(UC_ARM_REG_CPSR)
                uc.reg_write(UC_ARM_REG_CPSR, (cpsr & ~(1 << 5)) | ((ret & 1) << 5))
                self.loop_log.append(('EPI_RET', 0, ret, tuple(hex(v) for v in vals)))
                return

            # ---- 注入: 0xc5e 循环头首次改写 *(0x400c) ----
            if addr == 0xc5e and not self.injected:
                uc.mem_write(LCS_PTR, struct.pack('<I', INJECT_BUF))
                self.injected = True
                self.loop_log.append(('INJECT', 0, hex(INJECT_BUF),
                                      'mem[0x400c] <- INJECT_BUF'))

            # ---- 观察: 0xc68 ldrb r6,[r6,r2] 源字节读取 (r2=src idx) ----
            if addr == 0xc68:
                r2 = uc.reg_read(UC_ARM_REG_R2)
                r6 = uc.reg_read(UC_ARM_REG_R6)
                self.loop_log.append(('SRC_RD', r2, r6, 'src[r2] ptr'))

            # ---- 观察: 0xc6e strb r6,[r1,r0] dst 写入 (r0=dst idx, r6=byte) ----
            if addr == 0xc6e:
                r0 = uc.reg_read(UC_ARM_REG_R0)
                r6 = uc.reg_read(UC_ARM_REG_R6)
                self.loop_log.append(('DST_WR', r0, r6 & 0xff,
                                      'dst[%d]=0x%02x' % (r0, r6 & 0xff)))

            # ---- 观察: 0xc84 收尾前 dump 解码产物 (r1=buf) ----
            if addr == 0xc84:
                r1 = uc.reg_read(UC_ARM_REG_R1)
                self.final_r1 = r1
                try:
                    self.final_buf = uc.mem_read(r1, 96)
                except Exception as e:
                    self.loop_log.append(('DUMP_EXC', 0, 0, repr(e)))

            # ---- 观察: 0xc94 bx r2 尾调用去向 (r2=*(env 表+0x29c)) ----
            if addr == 0xc94:
                r2 = uc.reg_read(UC_ARM_REG_R2)
                r0 = uc.reg_read(UC_ARM_REG_R0)
                self.loop_log.append(('TAIL_BX', 0, r2, 'bx r2 -> %s, r0(env)=%s' % (hex(r2), hex(r0))))
                # 若 r2 指向 TRAP_BASE 范围, 记录将走的 trap 槽
                if TRAP_BASE + 0x2000 <= r2 < TRAP_BASE + 0x2000 + 0x3000:
                    idx = (r2 - (TRAP_BASE + 0x2000)) // 0x100
                    self.loop_log.append(('TAIL_TRAP', 0, idx, 'JNI idx=%d (0x%x)' % (idx, idx * 0x100)))

            super().on_code(uc, addr, size, user)
        except Exception as e:
            self.last_exc = (addr, e, traceback.format_exc())
            uc.emu_stop()


def run_case(name, payload):
    e = ProbeEmu(payload)
    e.uc.mem_write(INJECT_BUF, payload)
    e.uc.mem_write(INPTR, b'KEY_INPUT')
    try:
        regs = e.run(0xc1d, [ENV_PTR, 0x1234, INPTR])
    except Exception as ex:
        regs = {}
        log('  [run EXC]', repr(ex))
        if e.last_exc:
            log('  [on_code EXC @0x%x] %s' % (e.last_exc[0], e.last_exc[1]))
            log(e.last_exc[2])
    log('=' * 70)
    log('CASE: %s  payload_len=%d  injected=%s' % (name, len(payload), e.injected))
    log('final R0 = %s' % hex(regs.get('R0', 0)))
    log('EPI count = %d' % e.epi_count)
    log('-- loop / injection log (first 96) --')
    for rec in e.loop_log[:96]:
        log('   ', repr(rec))
    log('-- loop log total: %d --' % len(e.loop_log))
    # ---- 尾调观测: do_trap 处理槽 0x29c 时复制到 OUTBUF 并记 last_nsutf ----
    try:
        ob = bytes(e.uc.mem_read(OUTBUF, 96))
        log('OUTBUF(0x%x) 96B:' % OUTBUF, ob.hex())
        log('OUTBUF ascii:', repr(ob.decode('latin1', 'replace')))
        if hasattr(e, 'last_nsutf'):
            log('last_nsutf =', hex(e.last_nsutf))
    except Exception as ex:
        log('OUTBUF read exc:', ex)
    if e.final_buf is not None:
        b = e.final_buf
        log('-- decoded buffer (r1=0x%x, first %d bytes) --' % (e.final_r1, len(b)))
        log('  hex  :', b.hex())
        log('  latin:', repr(b.decode('latin1')))
        src = payload
        # 算法假设: dst[i] = src[2*i] (偶数字节抽取). 循环界=96 -> 48 次写入
        limit = len(b)  # 96
        expect = bytes(src[i] for i in range(0, min(limit * 2, len(src)), 2))[:limit]
        got = b[:len(expect)]
        log('-- hypothesis: dst[i] = src[2*i], i in 0..%d --' % (len(expect) - 1))
        log('  expect hex:', expect.hex())
        log('  got    hex:', got.hex())
        log('  MATCH     :', expect == got)
        if name == 'utf16':
            low = bytes(src[i] for i in range(0, len(src), 2))
            log('  UTF16LE low-byte join ascii:', repr(low[:64]))
    else:
        log('  final_buf = None (0xc84 未到达)')
    log('')
    log('---- injected_at_0xc5e:', e.injected)


if __name__ == '__main__':
    for fn in (OUTFILE, RUNLOG):
        if os.path.exists(fn):
            os.remove(fn)
    run_case('utf16', build_utf16_payload())
    run_case('ascii', build_ascii_payload())
    out = '\n'.join(_lines)
    with open(OUTFILE, 'w', encoding='utf-8') as f:
        f.write(out)
    with open(RUNLOG, 'w', encoding='utf-8') as f:
        f.write(out)
    print('written bytes:', os.path.getsize(OUTFILE))