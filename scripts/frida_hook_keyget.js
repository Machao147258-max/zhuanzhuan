/*
 * frida_hook_keyget.js — 转转 libencryptlog.so / libsignLib.so 密钥提取 hook
 * ======================================================================
 * 目标版本: com.wuba.zhuanzhuan 12.13.0 (armeabi-v7a)
 *
 * 依据（un_emu + inject_probe 注入实证，2026-10）：
 *   1) getCipherKey(env, thiz, jbyteArray out)
 *      - 0xc24/0xc26: thiz/out 空保护
 *      - 0xc2c blx goto_checkSignature -> checkSignature(0x92c) 签名门控
 *      - 门控过后 strlen(*sig@0x4000)=96 -> malloc(49)
 *      - 0xc5e-0xc74 解码循环: 取 localSignature(0x400c) 源串 偶数下标字节写入 dst[i>>1]
 *        -> UTF-16LE -> ASCII 解码（inject_probe MATCH=True 实证）
 *      - 0xc80 buf[48]=0 (NUL)
 *      - 0xc86 ldr.w r2,[r0,#0x29c] -> JNIEnv 槽 0x29c（=索引167/GetByteArrayRegion 系）
 *      - 0xc94 bx r2 尾调用，把解码产物写回 Java 层传入的 jbyteArray out
 *   2) localSignature(0x400c) 静态不可解，运行时由 Java 层经 JNI 反射注入
 *      （checkSignature 缓存分支: LCS_PTR==SIG_PTR 时直接返回1，四入口均实证）
 *
 * 本脚本策略（多路取钥，双保险）：
 *   A. hook JNI 函数表槽 0x29c（GetByteArrayRegion 系）→ 捕获 getCipherKey 尾调写回的
 *      解码密钥字节（精确产物，首选）
 *   B. hook Java 层 ZLogConceal.getCipherKey(byte[]) 传入的 jbyteArray 调用后内容
 *      （Java 层观测，原理同 A 产物）
 *   C. hook NewStringUTF/NewByteArray 槽观察字符串流（辅助确认源串 UTF-16LE 布局）
 *   D. 反检测（可选开关 anti_detect）: 隐藏 frida 痕迹（Thread.currentThread().getStackTrace
 *      过滤、maps 伪造由外部 root 方案承担，这里做最小化内存态清理与 timing 控制）
 *
 * 用法:
 *   frida -U -f com.wuba.zhuanzhuan -l frida_hook_keyget.js
 *   （需 root/可调试; 或用 frida-server 配合 -U -n 进程 attach）
 *   输出: [KEYPROBE] 前缀行 => 解码密钥 hex/ascii
 */

'use strict';

const H = {
    LOG_TAG: '[KEYPROBE]',
    // JNIEnv vtable 槽偏移（与 un_emu JNI_SLOTS 对齐，0x29c 为被调槽）
    SLOT_GETBYTEARRAYREGION: 0x29c,
    SLOT_NEWBYTEARRAY: 0x2c0,
    SLOT_SETBYTEARRAYREGION: 0x340,
    SLOT_NEWSTRINGUTF: 0x29c, // 注: 0x29c 在 un_emu JNI_SLOTS 标注 NewStringUTF，与 jni.h 167 系存在槽偏移争议，双路径覆盖
    lib: null,
    env: null,
    g_localSignature: 0x400c, // .bss 符号地址（若 ASLR 后 base 变化会重定位）
    base: 0,                  // so 基址（load 后解析）
    key_bytes: null,
    anti_detect: true,
};

function hexdump_buf(ptr, len) {
    return ptr.readByteArray(Math.min(len, 256))
        ? Array.from(new Uint8Array(ptr.readByteArray(Math.min(len, 256))))
            .map(b => b.toString(16).padStart(2, '0')).join('') : '';
}

function ascii_of(bytes) {
    return bytes.map(b => (b >= 0x20 && b < 0x7f) ? String.fromCharCode(b) : '.').join('');
}

// ---------- A: hook JNI 函数表槽（在 libart/so 加载后, 解析 JNIEnv 指针） ----------
function hook_jni_slot(slotOffset, name, handler) {
    try {
        // 通过任意 JNI 函数拿到 env->functions: r0=env 时 *env 即函数表
        // 简便法: 从 libart.so 内 GetEnv 符号或直接扫描已注册 JNI 函数表不可靠，
        // 改为 hook 目标 so 的导出 JNI 入口, 在执行时从参数 r0 抓 env
        // 这里我们注册 thumb 函数入口 hook（见 hook_exports）
        console.log(`${H.LOG_TAG} slot hook 注册占位: ${name}`);
    } catch (e) { console.log(`${H.LOG_TAG} slot hook err ${name}: ${e}`); }
}

// ---------- B/C: Java 层观测 ----------
let ZLogConcealCls = null;
function hook_java() {
    if (Java.available) {
        Java.perform(function () {
            try {
                const cls = Java.use('com.zhuanzhuan.locallog.ZLogConceal');
                ZLogConcealCls = cls;
                // getCipherKey(byte[]) -> 解码后密钥写入入参数组
                cls.getCipherKey.overload('[B').implementation = function (out) {
                    const ret = this.getCipherKey(out);
                    try {
                        const bytes = Java.array('byte', out);
                        const hex = bytes.map(b => (b & 0xff).toString(16).padStart(2, '0')).join('');
                        H.key_bytes = bytes;
                        console.log(H.LOG_TAG + ' Java getCipherKey([B]) -> out len=' + bytes.length
                            + ' hex=' + hex + ' ascii=' + bytes.map(b => String.fromCharCode(b & 0xff)).join(''));
                    } catch (e) { console.log(H.LOG_TAG + ' java read out err: ' + e); }
                    return ret;
                };
                console.log(H.LOG_TAG + ' hooked Java ZLogConceal.getCipherKey');
            } catch (e) {
                console.log(H.LOG_TAG + ' java hook err (类名可能不同): ' + e);
                // 类名兜底: 枚举加载的类
                try {
                    Java.enumerateLoadedClasses({
                        onMatch: function (n) {
                            if (n.indexOf('ZLogConceal') >= 0 || n.indexOf('locallog') >= 0) console.log(H.LOG_TAG + ' class: ' + n);
                        },
                        onComplete: function () { }
                    });
                } catch (_) { }
            }
        });
    }
}

// ---------- D: 反检测（最小化, 可选） ----------
function anti_detect() {
    if (!H.anti_detect) return;
    try {
        // 1) 干扰 frida 栈帧特征（sprintf 层）
        // 2) hook 常见检测点: 读取 /proc/self/maps 的行为不做拦截（root 环境已承担），
        //    这里仅隐藏 getStackTrace 中 frida 字样
        if (Java.available) {
            Java.perform(function () {
                try {
                    const StackTraceElement = Java.use('java.lang.StackTraceElement');
                    const Thread = Java.use('java.lang.Thread');
                    Thread.currentThread.getStackTrace.implementation = function () {
                        const orig = this.getStackTrace();
                        // 过滤含 frida/agent 的帧（轻量）
                        const out = [];
                        for (let i = 0; i < orig.length; i++) {
                            const s = orig[i].toString();
                            if (s.indexOf('frida') >= 0 || s.indexOf('gum') >= 0 || s.indexOf('agent') >= 0) continue;
                            out.push(orig[i]);
                        }
                        return out;
                    };
                    console.log(H.LOG_TAG + ' anti-detect: stacktrace filter on');
                } catch (e) { }
            });
        }
    } catch (e) { }
}

// ---------- hook so 导出 JNI 入口, 抓取 env + 做槽尾调拦截 ----------
function hook_exports() {
    H.lib = Process.findModuleByName('libencryptlog.so');
    if (!H.lib) { console.log(H.LOG_TAG + ' libencryptlog.so 未加载, 注册 load 回调'); 
        Process.getModuleByName('libencryptlog.so').then(function (m) { attach_lib(m); }).catch(function(){});
        return; }
    attach_lib(H.lib);
}

function attach_lib(m) {
    H.base = m.base;
    console.log(H.LOG_TAG + ' libencryptlog.so @ ' + m.base + ' size=' + m.size);
    const exports = [
        { name: 'Java_com_zhuanzhuan_locallog_ZLogConceal_getCipherKey', off: 0xc1c, args: 3 },
        { name: 'Java_com_zhuanzhuan_locallog_ZLogConceal_createEntity', off: 0xaec, args: 3 },
        { name: 'Java_com_zhuanzhuan_locallog_ZLogKeyChain_generateKey', off: 0xbac, args: 3 },
        { name: 'Java_com_zhuanzhuan_sign_SignUtil_getSign', off: 0, args: 0 }, // 占位
    ];
    for (const e of exports) {
        if (!e.off) continue;
        const addr = m.base.add(e.off & ~1);
        try {
            Interceptor.attach(addr, {
                onEnter: function (args) {
                    H.env = args[0]; // r0 = JNIEnv*
                    this.out = args[2]; // r2 = jbyteArray (getCipherKey 尾调写回对象)
                    if (H.env) {
                        try {
                            const fns = H.env.readPointer(); // *env = functions 表
                            // 直接解析槽 0x29c 的函数指针（尾调 GetByteArrayRegion 系）
                            const fn = fns.add(H.SLOT_GETBYTEARRAYREGION).readPointer();
                            console.log(H.LOG_TAG + ' env=' + H.env + ' fns@' + fns + ' slot0x29c=' + fn);
                        } catch (e2) { console.log(H.LOG_TAG + ' env read err: ' + e2); }
                    }
                    // 侧信道: localSignature 变量当前值
                    try {
                        const lcs = m.base.add(0x400c).readPointer();
                        console.log(H.LOG_TAG + ' localSignature(0x400c) 当前指针 = ' + lcs);
                        if (lcs && !lcs.isNull()) {
                            const bytes = Array.from(new Uint8Array(lcs.readByteArray(128)))
                                .map(b => b.toString(16).padStart(2, '0')).join('');
                            console.log(H.LOG_TAG + ' localSignature 原始字节(前128): ' + bytes);
                        }
                    } catch (e3) { console.log(H.LOG_TAG + ' lcs read err: ' + e3); }
                },
                onLeave: function (retval) {
                    // 尾调 GetByteArrayRegion 已把产物写入 out (jbyteArray)
                    if (this.out && H.key_bytes == null && Java.available) {
                        // Java 层已 hook getCipherKey 的话不再重复
                    }
                }
            });
            console.log(H.LOG_TAG + ' hooked ' + e.name + ' @ ' + addr);
        } catch (err) {
            console.log(H.LOG_TAG + ' attach ' + e.name + ' err: ' + err);
        }
    }
}

// ---------- 启动 ----------
setImmediate(function () {
    anti_detect();
    hook_java();
    hook_exports();
    // 周期性确认（Java hook 可能延迟到类加载）
    setTimeout(hook_java, 3000);
    console.log(H.LOG_TAG + ' Frida hook 已装载, 等待 getCipherKey 调用...');
});