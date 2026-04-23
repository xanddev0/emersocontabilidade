# 🚀 Emerson Contabilidade — Sistema de Despesas (Railway Deploy Ready)

**FastAPI + Static Frontend | SQLite | Admin + Cliente Painel**

## ✅ **Deploy Render/Railway (2min)**

### 1. **Railway (Web - 1min)**  
GitHub → railway.app → New Project → Link repo → Auto-deploy! 🚀

### 2. **Via Web (mais fácil)**
```
railway.app → New Project → Deploy from GitHub repo → [este repo]
→ railway.json detecta Docker → Build/Deploy auto
```

### 3. **Env Vars (Railway Dashboard → Variables)**
```
JWT_SECRET=$(openssl rand -hex 32)
ADMIN_EMAIL=emerson@contabilidade.com
ADMIN_PASSWORD=SuaSenhaForte2024!
CORS_ORIGINS=*
```

**Railway cria volume SQLite auto!** (Persistente)

## 🔗 **Acessos após Deploy**
```
Admin Login:     https://*.railway.app/login.html
Clientes:        https://*.railway.app/clientes.html  
API Health:      https://*.railway.app/api/health
Form Clientes:   https://*.railway.app/formulario/{token}
Painel Cliente:  https://*.railway.app/painel-cliente.html?token=abc123
```

## 🧪 **Teste Local (Docker)**
```
docker build -t despesas-app .
docker run -p 8000:8000 -e PORT=8000 despesas-app
# Acesse http://localhost:8000/login.html
```

## 📁 **Estrutura**
```
.
├── beck-end/         # FastAPI + SQLite
├── *.html/css/js     # Frontend servido por FastAPI
├── Dockerfile        # Railway build ✅
├── railway.json      # Config ✅
├── Procfile          # Fallback ✅
└── runtime.txt       # Python 3.11 ✅
```

## 🚀 **Status Deploy**
- [ ] GitHub repo linked
- [ ] Env vars set
- [ ] Deployed & tested

**Pronto! Deploy em ~3min 🚀**

### 1. **Railway.app**
```
1. railway.com → New Project → Deploy from GitHub repo
2. Conecte este repositório
3. Seleciona: railway.json (detecta Docker auto)
```

### 2. **Variáveis de Ambiente (Railway Dashboard)**
```
JWT_SECRET=sk-abc123... (gere em 1password ou openssl rand -hex 32 | tr -d '\n')
ADMIN_EMAIL=admin@seudominio.com
ADMIN_PASSWORD=Admin@2024SuperSegura!
CORS_ORIGINS=https://seudominio.railway.app,http://localhost:3000
```

### 3. **Acesso após Deploy**
```
Admin:      https://seudominio.railway.app/login.html
Clientes:   https://seudominio.railway.app/clientes.html
API:        https://seudominio.railway.app/api/health
```

## 🔧 **Funcionalidades**
- **Admin**: Login → Painel → Clientes → Parâmetros
- **Cliente**: `painel-cliente.html?token=ABC123` → Stats/Gráficos/PDF
- **Persistência**: Volume auto (Railway PostgreSQL ou SQLite)
- **Responsive**: Mobile/Tablet/Desktop

**Deploy em 3min!** 🚀
