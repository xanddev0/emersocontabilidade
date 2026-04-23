import sqlite3
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
DB_PATH = os.path.join(ROOT_DIR, "despesas.db")
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
print('DB contents (admin_usuarios):')
for row in conn.execute('SELECT * FROM admin_usuarios;'):
    print(dict(row))
conn.close()
print(\"Done.\")

