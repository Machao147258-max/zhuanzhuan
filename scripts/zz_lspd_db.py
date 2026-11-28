# -*- coding: utf-8 -*-
"""read modules_config.db: tables, modules, scope"""
import sqlite3, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
db = sqlite3.connect(r'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\modules_config.db')
cur = db.cursor()
print('--- tables ---')
for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'"):
    print(r)
print('--- modules ---')
try:
    for r in cur.execute('SELECT * FROM modules'):
        print(r)
except Exception as e:
    print('modules err:', e)
print('--- scope ---')
try:
    for r in cur.execute('SELECT * FROM scope'):
        print(r)
except Exception as e:
    print('scope err:', e)
print('--- schema ---')
for r in cur.execute("SELECT sql FROM sqlite_master WHERE type='table'"):
    print(r)