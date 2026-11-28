import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\crash_check2.txt'
l = open(p, encoding='utf-16-le', errors='replace').read()
print('=== crash buffer ===')
print(l[:4500])
print()
print('=== GIF/MMKV/UnsatisfiedLink mentions in captured ===')
l2 = open(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\captured_after_fix.txt', encoding='utf-8', errors='replace').read()
for kw in ['UnsatisfiedLinkError', 'libmmkv', 'GifImage', 'FATAL', 'FrescoDecode']:
    print(kw, l2.count(kw))
# check captured has new entries (net flow after fix)
import re
print('RESP 200 count:', len(re.findall(r'\[NetCap\]\[RESP\] code=200', l2)))
print('CHAIN-FINAL count:', len(re.findall(r'\[NetCap\]\[CHAIN-FINAL\]', l2)))
# tail of captured
print('--- tail 1500 ---')
print(l2[-1500:])