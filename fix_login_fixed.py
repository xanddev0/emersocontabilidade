import sys
sys.path.insert(0, 'beck-end')
import database as db
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
email = 'emerson.contador.assessoria@gmail.com'
senha = 'ED48e12ED%'[:50]  # Truncate for bcrypt
h = pwd_context.hash(senha)
db.criar_tabelas()
if db.contar_admins() == 0:
    db.inserir_admin(email, h)
    print('✅ Admin created: ' + email + ' / ' + senha)
else:
    conn = db.conectar()
    conn.execute('DELETE FROM admin_usuarios')
    db.inserir_admin(email, h)
    conn.close()
    print('✅ Admin reset: ' + email + ' / ' + senha)
print('Login fixed. Use email/senha above. Restart beck-end server if running.')
