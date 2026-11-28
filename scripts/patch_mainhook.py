import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'D:\汇总\lsp模块\test\src\com\lsp\universal\MainHook.java'
raw = open(p, 'rb').read()
t = raw.decode('utf-8')
anchor = '''                    case "net_capture":
                        NetworkCaptureHook.hook(lpparam.classLoader, hook, logger);
                        ok = true;
                        break;
                    default:'''
repl = '''                    case "net_capture":
                        NetworkCaptureHook.hook(lpparam.classLoader, hook, logger);
                        ok = true;
                        break;
                    case "sign_bypass":
                        SignBypassHook.hook(lpparam.classLoader, hook, logger);
                        ok = true;
                        break;
                    default:'''
assert t.count(anchor) == 1, 'anchor count=%d' % t.count(anchor)
t2 = t.replace(anchor, repl, 1)
# 确保 import 也在
if 'import com.lsp.universal.hooks.SignBypassHook;' not in t2:
    imp_anchor = 'import com.lsp.universal.hooks.NetworkCaptureHook;'
    assert t2.count(imp_anchor) == 1
    t2 = t2.replace(imp_anchor, imp_anchor + '\nimport com.lsp.universal.hooks.SignBypassHook;', 1)
open(p, 'w', encoding='utf-8', newline='').write(t2)
print('OK sign_bypass count:', t2.count('sign_bypass'))
print('OK SignBypassHook count:', t2.count('SignBypassHook'))