import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from time import time
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, Field

import database as db
import sqlite3

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent / ".env")
except ImportError:
    pass

# ── Config ───────────────────────────────────────────────
JWT_SECRET = os.getenv("JWT_SECRET", "mude-isso-em-prod-gerar-com-openssl-rand-hex-32")
JWT_ALG = "HS256"
JWT_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRE_HOURS", "24"))
ADMIN_EMAIL_ENV = os.getenv("ADMIN_EMAIL", "emerson.contador.assessoria@gmail.com")
ADMIN_PASSWORD_ENV = os.getenv("ADMIN_PASSWORD", "ED48e12ED%")

_cors_raw = os.getenv("CORS_ORIGINS", "*")
CORS_ORIGINS = [x.strip() for x in _cors_raw.split(",") if x.strip()] or ["*"]

ROOT_DIR = Path(__file__).resolve().parent.parent

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI(
    title="Sistema de Despesas",
    description="API + interface web — use /login.html após subir o servidor.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

db.criar_tabelas()


def _seed_admin():
    force_reset = os.getenv("ADMIN_FORCE_RESET", "false").lower() == "true"
    db_path = os.getenv("DB_PATH", "despesas.db")
    if force_reset or db.contar_admins() == 0:
        conn = sqlite3.connect(db_path)
        conn.execute("DELETE FROM admin_usuarios")
        conn.commit()
        conn.close()
        h = pwd_context.hash(ADMIN_PASSWORD_ENV)
        db.inserir_admin(ADMIN_EMAIL_ENV, h)
        action = "resetado" if force_reset else "criado"
        print(f"✅ Admin {action}: {ADMIN_EMAIL_ENV}")
        print("ATENÇÃO PRODUÇÃO: Defina ADMIN_EMAIL e ADMIN_PASSWORD no .env")
        print("e gere JWT_SECRET forte: openssl rand -hex 32")


_seed_admin()

# ── Rate limit simples (memória) — falhas de login por IP ──
_failed_login_ts: dict[str, list[float]] = {}
_RL_WINDOW = 60.0
_RL_MAX = 30


def _register_failed_login(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    now = time()
    bucket = _failed_login_ts.setdefault(ip, [])
    bucket[:] = [t for t in bucket if now - t < _RL_WINDOW]
    bucket.append(now)


def _check_login_rate_limit(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    now = time()
    bucket = _failed_login_ts.get(ip, [])
    bucket = [t for t in bucket if now - t < _RL_WINDOW]
    if len(bucket) >= _RL_MAX:
        raise HTTPException(
            status_code=429,
            detail="Muitas tentativas falhas. Aguarde cerca de um minuto.",
        )


api = APIRouter(prefix="/api")


# ── MODELOS ────────────────────────────────────────────────


class ClienteCreate(BaseModel):
    nome: str
    email: str
    telefone: Optional[str] = Field(None, max_length=20)
    endereco: Optional[str] = Field(None, max_length=300)
    empresa: Optional[str] = Field(None, max_length=200)
    localidade: Optional[str] = Field(None, max_length=100)
    dia_prazo: Optional[int] = 10


class DespesaItem(BaseModel):
    categoria: str = Field(..., max_length=200)
    valor: float = Field(..., ge=0)


class EnvioCreate(BaseModel):
    token: str
    mes: int = Field(..., ge=1, le=12)
    ano: int = Field(..., ge=2020, le=2040)
    despesas: list[DespesaItem]
    nome: Optional[str] = Field(None, max_length=300)
    empresa: Optional[str] = Field(None, max_length=300)


class AdminLogin(BaseModel):
    email: str
    senha: str


class ParametroCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=200)


# ── Auth ───────────────────────────────────────────────────


def criar_token_admin(email: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRE_HOURS)
    payload = {"sub": email.lower(), "role": "admin", "exp": exp}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def decodificar_token_jwt(token: str) -> str:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        if payload.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Acesso negado")
        return payload["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Sessão inválida ou expirada")


bearer_scheme = HTTPBearer(auto_error=False)


def get_admin_email(
    creds: Annotated[Optional[HTTPAuthorizationCredentials], Depends(bearer_scheme)],
) -> str:
    if creds is None or not creds.credentials:
        raise HTTPException(status_code=401, detail="Não autorizado")
    return decodificar_token_jwt(creds.credentials)


# ── Rotas API ──────────────────────────────────────────────


@api.get("/health")
def api_health():
    return {"status": "ok", "service": "despesas-api"}


@api.post("/auth/admin")
def login_admin(request: Request, dados: AdminLogin):
    _check_login_rate_limit(request)
    admin = db.buscar_admin_por_email(dados.email.strip().lower())
    if not admin or not pwd_context.verify(dados.senha, admin["senha_hash"]):
        _register_failed_login(request)
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    ip = request.client.host if request.client else "unknown"
    _failed_login_ts.pop(ip, None)
    return {
        "token": criar_token_admin(admin["email"]),
        "token_type": "bearer",
        "expires_in": JWT_EXPIRE_HOURS * 3600,
    }


@api.post("/clientes")
def criar_cliente(dados: ClienteCreate, _: str = Depends(get_admin_email)):
    email = dados.email.strip().lower()
    if db.buscar_cliente_por_email(email):
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    token = secrets.token_hex(16)
    cliente = db.inserir_cliente(
        dados.nome,
        email,
        token,
        dados.dia_prazo or 10,
        dados.empresa,
        dados.localidade,
        dados.telefone,
        dados.endereco,
    )
    return {"mensagem": "Cliente criado", "cliente": cliente}


@api.get("/clientes")
def listar_clientes(_: str = Depends(get_admin_email)):
    return db.listar_clientes()


@api.get("/clientes/{cliente_id}")
def buscar_cliente(cliente_id: int, _: str = Depends(get_admin_email)):
    cliente = db.buscar_cliente_por_id(cliente_id)
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return cliente


@api.delete("/clientes/{cliente_id}")
def deletar_cliente(cliente_id: int, _: str = Depends(get_admin_email)):
    db.deletar_cliente(cliente_id)
    return {"mensagem": "Cliente removido"}


@api.get("/admin/parametros")
def admin_listar_parametros(_: str = Depends(get_admin_email)):
    return db.listar_parametros_todos()


@api.post("/admin/parametros")
def admin_criar_parametro(dados: ParametroCreate, _: str = Depends(get_admin_email)):
    nome = dados.nome.strip()
    if len(nome) < 2:
        raise HTTPException(status_code=400, detail="Nome muito curto")
    try:
        return db.inserir_parametro(nome)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Já existe um parâmetro com esse nome")


@api.patch("/admin/parametros/{param_id}/desativar")
def admin_desativar_parametro(param_id: int, _: str = Depends(get_admin_email)):
    db.desativar_parametro(param_id)
    return {"ok": True}


@api.patch("/admin/parametros/{param_id}/reativar")
def admin_reativar_parametro(param_id: int, _: str = Depends(get_admin_email)):
    db.reativar_parametro(param_id)
    return {"ok": True}


@api.get("/formulario/{token}")
def info_formulario(token: str):
    cliente = db.buscar_cliente_por_token(token)
    if not cliente:
        raise HTTPException(status_code=404, detail="Link inválido")
    parametros = db.listar_parametros_ativos()
    return {
        "nome": cliente["nome"],
        "dia_prazo": cliente["dia_prazo"],
        "parametros_extras": parametros,
    }


@api.get("/formulario/{token}/historico")
def historico_formulario(token: str):
    cliente = db.buscar_cliente_por_token(token)
    if not cliente:
        raise HTTPException(status_code=404, detail="Link inválido")
    return db.historico_por_cliente_id(cliente["id"])


@api.post("/formulario/enviar")
def enviar_despesas(dados: EnvioCreate):
    cliente = db.buscar_cliente_por_token(dados.token.strip())
    if not cliente:
        raise HTTPException(status_code=404, detail="Token inválido")

    if not dados.despesas:
        raise HTTPException(status_code=400, detail="Informe ao menos uma despesa")

    despesas_normalizadas = []
    for item in dados.despesas:
        categoria = item.categoria.strip()
        if len(categoria) < 1:
            raise HTTPException(status_code=400, detail="Categoria inválida")
        despesas_normalizadas.append({
            "categoria": categoria,
            "valor": float(item.valor),
        })

    db.salvar_envio(
        cliente_id=cliente["id"],
        mes=dados.mes,
        ano=dados.ano,
        despesas=despesas_normalizadas,
        nome_completo=dados.nome,
        nome_empresa=dados.empresa,
    )
    return {"mensagem": "Despesas enviadas com sucesso!"}


@api.get("/painel/resumo")
def resumo_painel(_: str = Depends(get_admin_email)):
    return db.resumo_painel()


@api.get("/painel/status/{ano}/{mes}")
def status_mes(ano: int, mes: int, _: str = Depends(get_admin_email)):
    return db.status_todos_clientes(mes, ano)


@api.get("/painel/cliente/{cliente_id}/mes/{ano}/{mes}")
def detalhe_mes(cliente_id: int, ano: int, mes: int, _: str = Depends(get_admin_email)):
    dados = db.buscar_envio(cliente_id, mes, ano)
    if not dados:
        raise HTTPException(status_code=404, detail="Sem dados para este mês")
    return dados


@api.get("/painel/agregados/{ano}/{mes}")
def agregados_categorias(ano: int, mes: int, _: str = Depends(get_admin_email)):
    return db.agregado_categorias_mes(ano, mes)


@api.get("/painel/series/{ano}")
def series_ano(ano: int, _: str = Depends(get_admin_email)):
    return db.totais_por_mes_ano(ano)


app.include_router(api)


@app.get("/health")
def health_root():
    """Para balanceadores de carga / monitoramento."""
    return {"status": "ok"}


# ── Arquivos estáticos (HTML, CSS, config.js) — por último ─
if ROOT_DIR.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=str(ROOT_DIR), html=True),
        name="site",
    )
