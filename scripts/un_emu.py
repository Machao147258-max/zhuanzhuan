# -*- coding: utf-8 -*-
"""
Unicorn 指令级拟真加载器 for libencryptlog.so
不依赖 Android 模拟器。手工段映射 + GOT/重定位 + mock JNIEnv + hook_code 拦截 libc/JNI 调用。

段(vaddr/off/size)：
  LOAD1: 0x00000/0x00000/0x2c0d R-X (.plt .text .rodata)
  LOAD2: 0x3e34 /0x2e34 /0x1d4  R-W (.data.rel.ro .got .data .bss)
dynsym GLOB_DAT: GOT[0x3fa0]=&localSignature(0x400c)  GOT[0x3fa4]=&sig(0x4000)
  GOT[0x3fa8]=__stack_chk_guard  GOT[0x3fac]=__sF
PLT 导入(陷阱槽)：
  0x3fc8=__cxa_finalize 0x3fcc=__cxa_atexit 0x3fd0=strlen 0x3fd4=checkSignature自身
  0x3fd8=malloc 0x3fdc=__stack_chk_fail 0x3fe0=fprintf 0x3fe4=fflush 0x3fe8=abort
  0x3fec=__aeabi_memcpy 0x3ff0=__aeabi_memclr 0x3ff4=dladdr 0x3ff8=snprintf 0x3ffc=__gnu_Unwind_Find_exidx
"""
import sys
import struct, struct
from unicorn import *
from unicorn.arm_const import *

SO = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins\libencryptlog.so'
RODATA_HX = 0x25f0          # 内嵌 DER 证书 hex 文本
SIG_PTR   = 0x4000          # 全局 sig 指针变量
LCS_PTR   = 0x400c          # 全局 localSignature 指针变量
GOT0      = 0x3fa0          # GOT 基
ENV_TBL   = 0x900000        # mock JNIEnv 表
ENV_PTR   = 0x900100        # env 指针本体(指向 ENV_TBL)
HEAP      = 0x800000        # malloc 堆
HEAP_SZ   = 0x10000
INPTR     = 0x700000        # 输入字符串区
OUTBUF    = 0x700100        # 输出观测区

TRAP_BASE = 0xE0000000

# 陷阱槽 -> 语义
PLT_ACTIVE = {  # PLT 桩地址 -> 语义 (THUMB blx 到达时已切 ARM)
 0x858:'strlen', 0x864:'goto_checkSignature', 0x870:'malloc',
}
TRAP = {  # 其余 PLT/GOT 导入 (罕用, 兜底)
 0x3fc8:'cxa_finalize', 0x3fcc:'cxa_atexit', 0x3fdc:'stack_chk_fail', 0x3fe0:'fprintf',
 0x3fe4:'fflush', 0x3fe8:'abort', 0x3fec:'memcpy', 0x3ff0:'memclr',
 0x3ff4:'dladdr', 0x3ff8:'snprintf', 0x3ffc:'unwind_findexidx',
}
# 0x3fd4 = PLT 桩->checkSignature 自身地址 0x92d(THUMB)
trap_addr = {}
for i,(g,sem) in enumerate(TRAP.items()):
    trap_addr[g] = TRAP_BASE + i*0x100

JNI_SLOTS = {  # env 表槽偏移 -> 语义(仅被调用的)
 0x7c:'GetObjectClass', 0x84:'GetMethodID', 0x88:'CallObjectMethod',
 0x178:'JNI178', 0x17c:'JNI17c', 0x29c:'NewStringUTF', 0x2a4:'GetStringUTFChars',
 0x2c0:'NewByteArray', 0x340:'SetByteArrayRegion',
 0x2ac:'NewWeakGlobalRef', 0x2b4:'UTFCharsLen', 0x18:'FindClass', 0x1c4:'JNI1c4',
 0x1c8:'JNI1c8', 0x150:'CallStaticObjectMethod', 0x14c:'GetStaticMethodID',
}
calls_log = []
heap_cur  = [HEAP]
DIAG = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\un_diag.txt'
which_cache = ''

class Emu:
    def __init__(self):
        self.uc = Uc(UC_ARCH_ARM, UC_MODE_ARM + UC_MODE_THUMB)
        self.data = open(SO,'rb').read()
        self.setup_mem()
        self.setup_reloc()
        self.setup_jnienv()
        self.calls_log = []
        self.ret_pc_popped = 0
        self.last_sbar = None
        self.last_nsutf = None
        self.hook()

    def setup_mem(self):
        uc = self.uc
        # 段1: vaddr==off 0..0x2c0d (0x0-0x2fff 页)
        uc.mem_map(0, 0x3000, UC_PROT_ALL)
        uc.mem_write(0, self.data[:0x2c0d])
        # 段2: vaddr 0x3e34 off 0x2e34 size 0x1d4 -> 写入 0x3000-0x3fff 页的 0x3e34 处
        uc.mem_map(0x3000, 0x2000, UC_PROT_ALL)
        off = 0x2e34; va = 0x3e34
        uc.mem_write(va, self.data[off:off+0x1d4])
        # 额外区
        uc.mem_map(HEAP, HEAP_SZ, UC_PROT_ALL)
        uc.mem_map(INPTR, 0x4000, UC_PROT_ALL)             # in/outbuf 区 0x700000-0x703fff
        uc.mem_map(0x900000, 0x10000, UC_PROT_ALL)         # env 区
        uc.mem_map(TRAP_BASE, 0x10000, UC_PROT_ALL)        # trap 区
        uc.mem_map(0xA00000, 0x8000, UC_PROT_ALL)          # stack 区

    def setup_reloc(self):
        uc = self.uc
        w32 = lambda a,v: uc.mem_write(a, struct.pack('<I', v & 0xffffffff))
        # GLOB_DAT
        w32(GOT0, LCS_PTR)      # 0x3fa0 -> &localSignature
        w32(GOT0+4, SIG_PTR)    # 0x3fa4 -> &sig
        w32(GOT0+8, 0x3fb8)     # __stack_chk_guard(指向 mock)
        w32(GOT0+12, 0x3fbc)    # __sF
        uc.mem_write(0x3fb8, struct.pack('<I',0xdeadbeef))  # guard 值
        # PLT 导入槽 -> 陷阱地址 (0x3fd4 除外: 指向真实 checkSignature 0x92d THUMB)
        for g in TRAP:
            w32(g, trap_addr[g])
        w32(0x3fd4, 0x92d)
        # .data.rel.ro 内指针(pc 相对已解析,主要是 rodata 字符串地址,无需改)

    def setup_jnienv(self):
        uc = self.uc
        w32 = lambda a,v: uc.mem_write(a, struct.pack('<I', v & 0xffffffff))
        # 清零表
        uc.mem_write(ENV_TBL, b'\x00'*0x400)
        # 把 JNI_SLOTS 填成固定跳板地址(与 PLT trap 区分)
        base = TRAP_BASE + 0x2000
        for i,(off,sem) in enumerate(JNI_SLOTS.items()):
            w32(ENV_TBL+off, base + i*0x100)
        # env 指针
        w32(ENV_PTR, ENV_TBL)
        # sig / localSignature 指针变量 -> 都指向 rodata 证书 hex(相等→缓存分支:strlen+memcmp 恒等→返回1)
        w32(SIG_PTR, RODATA_HX)
        w32(LCS_PTR, RODATA_HX)

    def hook(self):
        self.uc.hook_add(UC_HOOK_CODE, self.on_code)
        self.uc.hook_add(UC_HOOK_MEM_INVALID, self.on_mem_invalid)
        self.last_pc = 0

    def on_mem_invalid(self, uc, access, address, size, value, user):
        print('[MEM_ERR] access=%s addr=%s size=%s last_pc=%s' % (access, hex(address), size, hex(self.last_pc)))
        return False

    def on_code(self, uc, addr, size, user):
        self.last_pc = addr
        if addr == 0xAB4:
            # 函数 epilogue: pop {r4,r5,r6,r7,pc}; 弹出槽含 LR 毒值(0xF00DF00D)会灌入 PC -> 拦截,记录后正常结束
            sp = uc.reg_read(UC_ARM_REG_SP)
            try:
                vals = struct.unpack('<5I', uc.mem_read(sp, 20))
            except Exception:
                vals = (0,0,0,0,0)
            calls_log.append(('EPILOGUE_0xab4', tuple(hex(v) for v in vals)))
            self.ret_pc_popped = vals[4]
            r0 = uc.reg_read(UC_ARM_REG_R0)
            calls_log.append(('RET_R0', hex(r0)))
            uc.emu_stop()
            return
        if TRAP_BASE <= addr < TRAP_BASE+0x3000:
            self.do_trap(uc, addr)
            return
        if addr in PLT_ACTIVE:
            self.do_plt(uc, addr)
            return
        if addr == 0xF00DF00D:
            uc.emu_stop()

    def do_plt(self, uc, addr):
        """THUMB blx 到达 PLT 桩时 CPU 已切 ARM; 直接模拟 libc 或放行 checkSignature"""
        sem = PLT_ACTIVE[addr]
        lr = uc.reg_read(UC_ARM_REG_LR)
        r0 = uc.reg_read(UC_ARM_REG_R0)
        r1 = uc.reg_read(UC_ARM_REG_R1)
        r2 = uc.reg_read(UC_ARM_REG_R2)
        calls_log.append(('PLT', sem, hex(r0), hex(r1), hex(lr)))
        if sem in ('strlen','malloc'):
            # 复用 trap 逻辑
            self.impl(uc, sem, r0, r1, r2)
            # 返回: 恢复调用者 THUMB 模式(lr bit0=1)
            uc.reg_write(UC_ARM_REG_PC, lr & ~1)
            cpsr = uc.reg_read(UC_ARM_REG_CPSR)
            uc.reg_write(UC_ARM_REG_CPSR, (cpsr & ~(1 << 5)) | ((lr & 1) << 5))
        elif sem == 'goto_checkSignature':
            # 跳板: 直接进入 checkSignature 本体 (THUMB 0x92c)
            uc.reg_write(UC_ARM_REG_PC, 0x92c)
            cpsr = uc.reg_read(UC_ARM_REG_CPSR)
            uc.reg_write(UC_ARM_REG_CPSR, (cpsr & ~(1 << 5)) | (1 << 5))
        # 其余 PLT 走 GOT trap 兜底

    def impl(self, uc, sem, r0, r1, r2):
        if sem == 'strlen':
            buf = self.rd(uc, r0)
            n = buf.index(0) if b'\0' in buf else len(buf)
            uc.reg_write(UC_ARM_REG_R0, n)
        elif sem == 'malloc':
            cur = heap_cur[0]
            sz = r0 & 0xfffffff
            sz = (sz + 15) & ~15
            uc.reg_write(UC_ARM_REG_R0, cur)
            heap_cur[0] = cur + sz

    def do_trap(self, uc, addr):
        lr = uc.reg_read(UC_ARM_REG_LR)
        r0 = uc.reg_read(UC_ARM_REG_R0)
        r1 = uc.reg_read(UC_ARM_REG_R1)
        r2 = uc.reg_read(UC_ARM_REG_R2)
        r3 = uc.reg_read(UC_ARM_REG_R3)
        # 判断是哪类
        if addr < TRAP_BASE + 0x2000:
            # PLT 类
            for g,ta in trap_addr.items():
                if addr == ta:
                    sem = TRAP[g]; break
            else:
                sem = 'plt_unk'
            calls_log.append(('PLT', sem, hex(r0), hex(r1), hex(r2)))
            if sem == 'strlen':
                self.impl(uc, 'strlen', r0, r1, r2)
            elif sem == 'malloc':
                self.impl(uc, 'malloc', r0, r1, r2)
            elif sem == 'memcpy':
                src = self.rd(uc, r1)
                uc.mem_write(r0, src[:r2])
                uc.reg_write(UC_ARM_REG_R0, r0)
            elif sem == 'memclr':
                uc.mem_write(r0, b'\x00'*r2)
                uc.reg_write(UC_ARM_REG_R0, r0)
            elif sem == 'snprintf':
                uc.reg_write(UC_ARM_REG_R0, 0)
            elif sem in ('dladdr','__cxa_finalize','cxa_atexit','fflush'):
                uc.reg_write(UC_ARM_REG_R0, 0)
            elif sem == 'fprintf':
                uc.reg_write(UC_ARM_REG_R0, 0)
            elif sem in ('abort','stack_chk_fail'):
                print('[!] abort/stack_chk_fail called'); uc.emu_stop(); return
            elif sem == 'unwind_findexidx':
                uc.reg_write(UC_ARM_REG_R0, 0)
        else:
            # JNI 类
            off = None
            for o,(t,t_add) in enumerate([(x[0], x[1]) for x in [] ]): pass
            # 找槽
            jbase = TRAP_BASE + 0x2000
            idx = (addr - jbase) // 0x100
            items = list(JNI_SLOTS.items())
            if idx < len(items):
                off, sem = items[idx]
            else:
                sem = 'jni_unk' + hex(addr)
            calls_log.append(('JNI', sem, hex(off), hex(r0), hex(r1), hex(r2), hex(r3)))
            if sem == 'NewByteArray':
                # 返回堆指针(当作数组)
                cur = heap_cur[0]
                uc.reg_write(UC_ARM_REG_R0, cur)
            elif sem == 'SetByteArrayRegion':
                # r0=env r1=arr r2=off r3=len, [sp]=src
                sp = uc.reg_read(UC_ARM_REG_SP)
                src = uc.mem_read(sp, 4)
                src = struct.unpack('<I', src)[0]
                data = self.rd(uc, src)
                uc.mem_write(r1 + r2, data[:r3])
                self.last_sbar = (r1, r2, r3, src)
            elif sem == 'GetStringUTFChars':
                uc.reg_write(UC_ARM_REG_R0, r1)  # 返回原串
            elif sem == 'NewStringUTF':
                # 复制串到 OUTBUF 供观测
                s = self.rd(uc, r1)
                uc.mem_write(OUTBUF, s[:200])
                if b'\0' not in s[:200]:
                    uc.mem_write(OUTBUF+min(len(s),199), b'\0')
                self.last_nsutf = s
                uc.reg_write(UC_ARM_REG_R0, OUTBUF + 0x100)  # 伪 jstring
            elif sem in ('GetObjectClass','GetMethodID','CallObjectMethod','FindClass',
                         'CallStaticObjectMethod','GetStaticMethodID','JNI178','JNI17c',
                         'NewWeakGlobalRef','UTFCharsLen','JNI1c4','JNI1c8'):
                uc.reg_write(UC_ARM_REG_R0, 0x1234)  # 伪对象/方法ID
        # 恢复调用者 THUMB 模式 (LR bit0=1 表示 Thumb 调用者)
        if lr & 1:
            uc.reg_write(UC_ARM_REG_PC, lr & ~1)
        cpsr = uc.reg_read(UC_ARM_REG_CPSR)
        uc.reg_write(UC_ARM_REG_CPSR, (cpsr & ~(1 << 5)) | ((lr & 1) << 5))

    def rd(self, uc, addr, n=0x800):
        if addr == 0: return b''
        try:
            return uc.mem_read(addr, n)
        except UcError:
            return b''

    def run(self, entry, args, steps=600000):
        uc = self.uc
        self.last_pc = 0
        # 设置调用约定: r0..r3 参数, lr=哨兵
        for i,v in enumerate(args):
            uc.reg_write([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3][i], v)
        uc.reg_write(UC_ARM_REG_SP, 0xA00000 + 0x8000)   # SP 栈顶
        uc.reg_write(UC_ARM_REG_LR, 0xF00DF00D)
        global heap_cur; heap_cur[0] = HEAP
        # entry 为奇数 THUMB 地址, Unicorn 按 bit0=1 自动进入 Thumb 模式
        # (勿先手动置 CPSR.T: emu_start 会重置 CPU 状态, 偶数地址会被当 ARM 解码)
        try:
            uc.emu_start(entry, 0, count=steps, timeout=0)
        except UcError as ex:
            print('[UC_ERR]', ex)
            import traceback; traceback.print_exc()
            print('last_pc =', hex(self.last_pc))
            with open(DIAG, 'a', encoding='utf-8') as f:
                f.write('\n=== EXC ' + which_cache + ' ===\n')
                f.write('[UC_ERR] %s last_pc=%s\n' % (ex, hex(self.last_pc)))
                for r in ['R0','R1','R2','R3','R4','R5','R6','R7','R8','SB','FP','SP','LR','PC','CPSR']:
                    try:
                        val = uc.reg_read(getattr(UC_ARM_REG, r))
                        f.write('%s=%s\n' % (r, hex(val)))
                    except Exception:
                        pass
                f.write('--- stack @SP ---\n')
                sp = uc.reg_read(UC_ARM_REG_SP)
                try:
                    f.write(uc.mem_read(sp-0x40, 0x80).hex() + '\n')
                except Exception:
                    pass
            raise
        _reg = {'R0':UC_ARM_REG_R0,'R1':UC_ARM_REG_R1,'R2':UC_ARM_REG_R2,'R3':UC_ARM_REG_R3,'R4':UC_ARM_REG_R4,'R5':UC_ARM_REG_R5,'R6':UC_ARM_REG_R6,'R7':UC_ARM_REG_R7,'R8':UC_ARM_REG_R8,'SB':UC_ARM_REG_SB,'FP':UC_ARM_REG_FP,'SP':UC_ARM_REG_SP,'LR':UC_ARM_REG_LR,'PC':UC_ARM_REG_PC}
        return {r: uc.reg_read(_reg[r]) for r in ['R0','R1','R2','R3','R4','R5','R6','R7','R8','SB','FP','SP','LR','PC']}

    @staticmethod
    def _mapped(addr):
        return True

def main():
    e = Emu()
    which = sys.argv[1] if len(sys.argv)>1 else 'getCipherKey'
    print('mock JNIEnv @', hex(ENV_TBL), 'env ptr @', hex(ENV_PTR))
    if which == 'checkSignature':
        # r0=env, r1=jclass(伪), (第二参原为 jstring? 但 JNI 导出签名只有 env+thiz)
        # 用缓存分支: sig==localSignature -> 返回 1
        e.uc.mem_write(INPTR, b'abcd')
        regs = e.run(0x92d, [ENV_PTR, 0x1234])   # 奇数=THUMB 入口
        print('checkSignature ret r0 =', regs['R0'])
    elif which == 'generateKey':
        # generateKey(env, thiz, jstring src, int len): r0=env r1=thiz r2=src r3=len
        e.uc.mem_write(INPTR, b'HelloKeyWorld123')
        regs = e.run(0xbad, [ENV_PTR, 0x1234, INPTR, 8])   # 奇数=THUMB
        print('generateKey r0 =', hex(regs['R0']))
        if e.last_sbar:
            arr, off, ln, src = e.last_sbar
            data = e.rd(e.uc, arr+off, ln)
            print('SetByteArrayRegion dst:', data)
    elif which == 'getCipherKey':
        # getCipherKey(env, thiz, jstring key): r0=env r1=thiz r2=key
        e.uc.mem_write(INPTR, b'KEY_INPUT')
        regs = e.run(0xc1d, [ENV_PTR, 0x1234, INPTR])   # 奇数=THUMB
        print('getCipherKey r0 =', hex(regs['R0']))
        if e.last_nsutf:
            print('NewStringUTF extracted:', e.last_nsutf)
            print('as hex:', e.last_nsutf.hex())
    elif which == 'createEntity':
        e.uc.mem_write(INPTR, b'ENTITY_KEY')
        regs = e.run(0xaed, [ENV_PTR, 0x1234, INPTR])   # 奇数=THUMB
        print('createEntity r0 =', hex(regs['R0']))
    print('\n--- calls ---')
    seen = set()
    for c in calls_log:
        k = (c[0], c[1])
        if k not in seen:
            seen.add(k); print(c)
    print('total calls:', len(calls_log))

if __name__ == '__main__':
    main()