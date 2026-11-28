import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'D:\汇总\lsp模块\test\src\com\lsp\universal\hooks\SignBypassHook.java'
raw = open(p, 'rb').read()
t = raw.decode('utf-8')

# 1) 删 hook() 内的 A 调用块（含 okA 声明）
a1 = '''    public static boolean hook(ClassLoader cl, ConfigLoader.HookConfig cfg, FileLogger logger) {
        boolean okA = true, okB = true, okC = true;
        try {
            hookSystemLoadLibrary(logger);
        } catch (Throwable t) {
            okA = false;
            if (logger != null) logger.log("[SignBypass] A(System.loadLibrary) fail: " + t);
        }
        try {
            hookSignUtilGetSign(cl, logger);
'''
r1 = '''    public static boolean hook(ClassLoader cl, ConfigLoader.HookConfig cfg, FileLogger logger) {
        boolean okB = true, okC = true;
        try {
            hookSignUtilGetSign(cl, logger);
'''
assert t.count(a1) == 1, 'A1 count=%d' % t.count(a1)
t = t.replace(a1, r1, 1)

# 2) ok 判定改 B||C
a2 = '        boolean ok = okA || okB || okC;\n        if (logger != null) logger.log("[SignBypass] install result A=" + okA + " B=" + okB + " C=" + okC + " overall=" + ok);\n'
r2 = '        boolean ok = okB || okC;\n        if (logger != null) logger.log("[SignBypass] install result B=" + okB + " C=" + okC + " overall=" + ok);\n'
assert t.count(a2) == 1, 'A2 count=%d' % t.count(a2)
t = t.replace(a2, r2, 1)

# 3) 找到 hookSystemLoadLibrary 方法整体删除：从注释行 62 到 hookSignUtilGetSign 前的空行
import re
m = re.search(r'\n    /\* ---------- A: System\.loadLibrary 吞 "signLib" ---------- \*/\n    private static void hookSystemLoadLibrary.*?(?=\n    /\* ---------- B:)', t, re.S)
assert m, 'A-method not found'
t = t[:m.start()] + '\n' + t[m.end():]

# 4) 更新类注释：A 标注已移除
t = t.replace(''' * 方案（三合一，互不依赖，可独立生效）:
 *  A. hook java.lang.System.loadLibrary(String): 库名含 "signLib" 时 setResult(null)
 *     -> SignUtil.<clinit> 不再抛 UnsatisfiedLinkError，类可正常初始化。
 *  B. hook SignUtil.getSign(Map): 返回反射构造 android.util.Pair("", "")
''', ''' * 方案（B/C 双保险，互不依赖，可独立生效）:
 *  [A 已移除] hook System.loadLibrary 会破坏 LSPosed Dobby(Vector_)/APEX
 *     namespace 加载链, 引发 NetworkUtils.<clinit> 中 libframework-connectivity-jni.so
 *     dlopen not found 早期崩溃（Android 15 handleBindApplication）, 故废弃。
 *  B. hook SignUtil.getSign(Map): 返回反射构造 android.util.Pair("", "")
''', 1)

open(p, 'w', encoding='utf-8', newline='').write(t)
print('OK. hookSystemLoadLibrary remaining:', t.count('hookSystemLoadLibrary'))
print('OK. okA remaining:', t.count('okA'))
print('OK. sign_bypass methods:', t.count('hookSignUtilGetSign'), t.count('hookSignInterceptor'))