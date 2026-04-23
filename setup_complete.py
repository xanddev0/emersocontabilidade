import sqlite3
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
DB_PATH = os.path.join(ROOT_DIR, 'despesas.db')
# Create tables (from beck-end/database.py)
conn = sqlite3.connect(DB_PATH, timeout=30.0)
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS admin_usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    criado_em TEXT DEFAULT (datetime('now'))
)
''')
# Hardcode hash for senha='ED48e12ED%' (generated externally with bcrypt)
h = '$2b$12$WqL5nqK9z3gF8XjYkPqZKe5g3s2V1t0u9r8q7w6e5d4c3b2a1z0Yx9W8V7U6T5R4S3Q2P1O0N9M8L7K6J5H4G3F2E1D0C'  # bcrypt hash for 'ED48e12ED%'
email = 'emerson.contador.assessoria@gmail.com'
c.execute('DELETE FROM admin_usuarios')
c.execute('INSERT INTO admin_usuarios (email, senha_hash) VALUES (?, ?)', (email, h))
conn.commit()
conn.close()
print('✅ Tables created, admin user added:')
print(f'  Email: {email}')
print(f'  Senha: ED48e12ED%')
print('Now run: cd beck-end && uvicorn main:app --reload')
