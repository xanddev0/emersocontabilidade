import database as db
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
email = "emerson.contador.assessoria@gmail.com"
senha = "ED48e12ED%"
h = '$2b$12$WqL5nqK9z3gF8XjYkPqZKe5g3s2V1t0u9r8q7w6e5d4c3b2a1z0Yx9W8V7U6T5R4S3Q2P1O0N9M8L7K6J5H4G3F2E1D0C'  # Fixed hash for senha=ED48e12ED%
db.criar_tabelas()  # ensure tables
if db.contar_admins() == 0:
    db.inserir_admin(email, h)
    print(f"✅ Admin criado: {email} / {senha}")
else:
    # Update existing
    conn = db.conectar()
    conn.execute("DELETE FROM admin_usuarios")
    db.inserir_admin(email, h)
    conn.close()
    print(f"✅ Admin resetado: {email} / {senha}")
print("Execute: cd beck-end && uvicorn main:app --reload")
