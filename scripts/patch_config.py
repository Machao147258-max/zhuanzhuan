import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\config_device.json'
raw = open(p, 'rb').read()
t = raw.decode('utf-8')
anchor = '{\r\n     "type": "net_capture"\r\n    }'
repl   = '{\r\n     "type": "net_capture"\r\n    },\r\n    {\r\n     "type": "sign_bypass"\r\n    }'
assert t.count(anchor) == 1, 'anchor count = %d' % t.count(anchor)
t2 = t.replace(anchor, repl, 1)
open(p, 'w', encoding='utf-8', newline='').write(t2)
print('OK; sign_bypass count =', t2.count('sign_bypass'))
print(t2[-260:])