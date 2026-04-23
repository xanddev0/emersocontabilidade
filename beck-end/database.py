import os
import json
import sqlite3
from datetime import datetime

DB_PATH = os.getenv("DB_PATH", "despesas.db")

def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def _parse_despesas(raw):
    if not raw:
        return []
    try:
        despesas = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return []
    itens = []
    for item in despesas:
        if not isinstance(item, dict):
            continue
        categoria = str(item.get("categoria", "")).strip()
        try:
            valor = float(item.get("valor", 0) or 0)
        except (TypeError, ValueError):
            valor = 0.0
        if categoria:
            itens.append({"categoria": categoria, "valor": valor})
    return itens

def _serializar_cliente(row):
    if not row:
        return None
    item = dict(row)
    return {
        "id": item["id"],
        "nome": item["nome"],
        "email": item["email"],
        "token": item["token"],
        "token_acesso": item["token"],
        "dia_prazo": item["dia_prazo"],
        "empresa": item["empresa"],
        "localidade": item["localidade"],
        "telefone": item["telefone"],
        "endereco": item["endereco"],
        "created_at": item["created_at"],
        "criado_em": item["created_at"],
    }

def _serializar_parametro(row):
    if not row:
        return None
    item = dict(row)
    return {
        "id": item["id"],
        "nome": item["nome"],
        "ativo": item["ativo"],
        "ordem": item["id"],
        "created_at": item["created_at"],
        "criado_em": item["created_at"],
    }

def _serializar_envio(row):
    if not row:
        return None
    item = dict(row)
    despesas = _parse_despesas(item.get("despesas_json"))
    return {
        "id": item["id"],
        "cliente_id": item["cliente_id"],
        "mes": item["mes"],
        "ano": item["ano"],
        "nome_completo": item.get("nome_completo"),
        "nome_empresa": item.get("nome_empresa"),
        "despesas": despesas,
        "total": float(item.get("total") or 0),
        "data_envio": item["data_envio"],
        "enviado_em": item["data_envio"],
    }

def criar_tabelas():
    conn = conectar()
    c = conn.cursor()
    
    # Admin
    c.execute("""
    CREATE TABLE IF NOT EXISTS admin_usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        senha_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Clientes
    c.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        token TEXT UNIQUE NOT NULL,
        dia_prazo INTEGER DEFAULT 10,
        empresa TEXT,
        localidade TEXT,
        telefone TEXT,
        endereco TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Parametros
    c.execute("""
    CREATE TABLE IF NOT EXISTS parametros (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT UNIQUE NOT NULL,
        ativo BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Envios (despesas)
    c.execute("""
    CREATE TABLE IF NOT EXISTS envios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        mes INTEGER NOT NULL,
        ano INTEGER NOT NULL,
        nome_completo TEXT,
        nome_empresa TEXT,
        despesas_json TEXT NOT NULL,
        total REAL DEFAULT 0,
        data_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(cliente_id) REFERENCES clientes(id)
    )
    """)
    c.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_envios_cliente_mes_ano
    ON envios (cliente_id, mes, ano)
    """)
    
    conn.commit()
    conn.close()

def contar_admins():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM admin_usuarios")
    count = c.fetchone()[0]
    conn.close()
    return count

def inserir_admin(email, senha_hash):
    conn = conectar()
    c = conn.cursor()
    c.execute(
        "INSERT INTO admin_usuarios (email, senha_hash) VALUES (?, ?)",
        (email.strip().lower(), senha_hash),
    )
    conn.commit()
    conn.close()

def buscar_admin_por_email(email):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM admin_usuarios WHERE LOWER(email) = LOWER(?) LIMIT 1", (email,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

# Clientes funcs
def buscar_cliente_por_email(email):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM clientes WHERE LOWER(email) = LOWER(?) LIMIT 1", (email.strip(),))
    row = c.fetchone()
    conn.close()
    return _serializar_cliente(row)

def inserir_cliente(nome, email, token, dia_prazo, empresa=None, localidade=None, telefone=None, endereco=None):
    conn = conectar()
    c = conn.cursor()
    c.execute("""INSERT INTO clientes (nome, email, token, dia_prazo, empresa, localidade, telefone, endereco)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", (
                     nome.strip(),
                     email.strip().lower(),
                     token.strip(),
                     dia_prazo,
                     empresa.strip() if isinstance(empresa, str) and empresa.strip() else None,
                     localidade.strip() if isinstance(localidade, str) and localidade.strip() else None,
                     telefone.strip() if isinstance(telefone, str) and telefone.strip() else None,
                     endereco.strip() if isinstance(endereco, str) and endereco.strip() else None,
                 ))
    conn.commit()
    cliente_id = c.lastrowid
    conn.close()
    return buscar_cliente_por_id(cliente_id)

def listar_clientes():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM clientes ORDER BY nome")
    rows = c.fetchall()
    conn.close()
    return [_serializar_cliente(row) for row in rows]

def buscar_cliente_por_id(cliente_id):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM clientes WHERE id = ? LIMIT 1", (cliente_id,))
    row = c.fetchone()
    conn.close()
    return _serializar_cliente(row)

def deletar_cliente(cliente_id):
    conn = conectar()
    c = conn.cursor()
    c.execute("DELETE FROM envios WHERE cliente_id = ?", (cliente_id,))
    c.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    conn.commit()
    conn.close()

def buscar_cliente_por_token(token):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM clientes WHERE token = ? LIMIT 1", (token.strip(),))
    row = c.fetchone()
    conn.close()
    return _serializar_cliente(row)

# Parametros
def listar_parametros_todos():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM parametros ORDER BY nome")
    rows = c.fetchall()
    conn.close()
    return [_serializar_parametro(row) for row in rows]

def inserir_parametro(nome):
    conn = conectar()
    c = conn.cursor()
    c.execute("INSERT INTO parametros (nome) VALUES (?)", (nome.strip(),))
    param_id = c.lastrowid
    conn.commit()
    conn.close()
    return buscar_parametro_por_id(param_id)

def buscar_parametro_por_id(param_id):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM parametros WHERE id = ? LIMIT 1", (param_id,))
    row = c.fetchone()
    conn.close()
    return _serializar_parametro(row)

def desativar_parametro(param_id):
    conn = conectar()
    c = conn.cursor()
    c.execute("UPDATE parametros SET ativo = 0 WHERE id = ?", (param_id,))
    conn.commit()
    conn.close()

def reativar_parametro(param_id):
    conn = conectar()
    c = conn.cursor()
    c.execute("UPDATE parametros SET ativo = 1 WHERE id = ?", (param_id,))
    conn.commit()
    conn.close()

def listar_parametros_ativos():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM parametros WHERE ativo = 1 ORDER BY nome")
    rows = c.fetchall()
    conn.close()
    return [_serializar_parametro(row) for row in rows]

# Envios
def salvar_envio(cliente_id, mes, ano, despesas, nome_completo=None, nome_empresa=None):
    itens = []
    for item in despesas:
        if isinstance(item, dict):
            categoria = str(item.get("categoria", "")).strip()
            valor = float(item.get("valor", 0) or 0)
        else:
            categoria = str(getattr(item, "categoria", "")).strip()
            valor = float(getattr(item, "valor", 0) or 0)
        if categoria:
            itens.append({"categoria": categoria, "valor": valor})
    despesas_json = json.dumps(itens, ensure_ascii=False)
    total = sum(item["valor"] for item in itens)
    conn = conectar()
    c = conn.cursor()
    c.execute("""INSERT INTO envios (cliente_id, mes, ano, nome_completo, nome_empresa, despesas_json, total)
                 VALUES (?, ?, ?, ?, ?, ?, ?)
                 ON CONFLICT(cliente_id, mes, ano)
                 DO UPDATE SET
                   nome_completo=excluded.nome_completo,
                   nome_empresa=excluded.nome_empresa,
                   despesas_json=excluded.despesas_json,
                   total=excluded.total,
                   data_envio=CURRENT_TIMESTAMP""", (
                       cliente_id,
                       mes,
                       ano,
                       nome_completo.strip() if isinstance(nome_completo, str) and nome_completo.strip() else None,
                       nome_empresa.strip() if isinstance(nome_empresa, str) and nome_empresa.strip() else None,
                       despesas_json,
                       total,
                 ))
    conn.commit()
    conn.close()

def historico_por_cliente_id(cliente_id):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM envios WHERE cliente_id = ? ORDER BY ano DESC, mes DESC", (cliente_id,))
    rows = c.fetchall()
    conn.close()
    return [_serializar_envio(row) for row in rows]

def buscar_envio(cliente_id, mes, ano):
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT * FROM envios WHERE cliente_id = ? AND mes = ? AND ano = ? LIMIT 1", (cliente_id, mes, ano))
    row = c.fetchone()
    conn.close()
    return _serializar_envio(row)

# Painel
def resumo_painel():
    conn = conectar()
    c = conn.cursor()
    agora = datetime.now()
    mes_atual = agora.month
    ano_atual = agora.year
    c.execute("SELECT COUNT(*) as total_clientes FROM clientes")
    total_clientes = c.fetchone()["total_clientes"]
    c.execute("SELECT COUNT(*) as total_envios FROM envios")
    total_envios = c.fetchone()["total_envios"]
    c.execute("SELECT COALESCE(SUM(total), 0) as total_valor FROM envios")
    total_valor = c.fetchone()["total_valor"]
    c.execute("SELECT COUNT(*) as enviados_mes_atual FROM envios WHERE mes = ? AND ano = ?", (mes_atual, ano_atual))
    enviados_mes_atual = c.fetchone()["enviados_mes_atual"]
    conn.close()
    pendentes_mes_atual = max(total_clientes - enviados_mes_atual, 0)
    return {
        "total_clientes": total_clientes,
        "total_envios": total_envios,
        "total_valor": float(total_valor),
        "enviados_mes_atual": enviados_mes_atual,
        "pendentes_mes_atual": pendentes_mes_atual,
    }

def status_todos_clientes(mes, ano):
    conn = conectar()
    c = conn.cursor()
    c.execute("""
    SELECT c.id, c.nome, c.empresa, c.dia_prazo, c.created_at,
           COUNT(e.id) as num_envios,
           MAX(e.data_envio) as data_envio,
           COALESCE(SUM(e.total), 0) as total_mes
    FROM clientes c
    LEFT JOIN envios e ON c.id = e.cliente_id AND e.mes=? AND e.ano=?
    GROUP BY c.id, c.nome, c.empresa, c.dia_prazo, c.created_at
    ORDER BY c.nome
    """, (mes, ano))
    rows = c.fetchall()
    conn.close()
    hoje = datetime.now()
    resultado = []
    for row in rows:
        item = dict(row)
        enviou = int(item["num_envios"] or 0) > 0
        atrasado = (
            not enviou and (
                ano < hoje.year or
                (ano == hoje.year and mes < hoje.month) or
                (ano == hoje.year and mes == hoje.month and hoje.day > int(item["dia_prazo"] or 10))
            )
        )
        resultado.append({
            "cliente_id": item["id"],
            "id": item["id"],
            "nome": item["nome"],
            "empresa": item["empresa"],
            "dia_prazo": item["dia_prazo"],
            "criado_em": item["created_at"],
            "num_envios": item["num_envios"],
            "enviou": enviou,
            "atrasado": atrasado,
            "status": "Enviado" if enviou else ("Atrasado" if atrasado else "Pendente"),
            "enviado_em": item["data_envio"],
            "total": float(item["total_mes"] or 0),
        })
    return resultado

def agregado_categorias_mes(ano, mes):
    conn = conectar()
    c = conn.cursor()
    c.execute("""
    SELECT 
    json_extract(value, '$.categoria') as categoria,
    SUM(json_extract(value, '$.valor')) as total
    FROM envios, json_each(despesas_json)
    WHERE ano=? AND mes=?
    GROUP BY categoria
    ORDER BY total DESC
    """, (ano, mes))
    rows = c.fetchall()
    conn.close()
    return [{"categoria": r["categoria"], "total": float(r["total"] or 0)} for r in rows]

def totais_por_mes_ano(ano):
    conn = conectar()
    c = conn.cursor()
    c.execute("""
    SELECT mes, COALESCE(SUM(total), 0) as total
    FROM envios
    WHERE ano=?
    GROUP BY mes
    ORDER BY mes
    """, (ano,))
    rows = c.fetchall()
    conn.close()
    return [{"mes": r["mes"], "total": float(r["total"])} for r in rows]

