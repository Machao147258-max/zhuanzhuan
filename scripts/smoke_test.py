# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19')
import un_emu as U

print('un_emu loaded, Emu=' , hasattr(U, 'Emu'))
e = U.Emu()
print('Emu constructed OK')
print('R0 after run(0x92d) =', hex(e.run(0x92d, [U.ENV_PTR, 0x1234])['R0']))