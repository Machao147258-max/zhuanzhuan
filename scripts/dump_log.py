import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
t = open(r'D:\know base\模拟器识别\识别日志.md', encoding='utf-8', errors='replace').read()
print(t)