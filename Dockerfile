# Usa Python 3.11 (compatível com pydantic)
FROM python:3.11-slim

# Diretório principal
WORKDIR /app

# Instala dependências do sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copia requirements primeiro (melhor para cache)
COPY beck-end/requirements.txt ./beck-end/

# Instala dependências Python
RUN pip install --no-cache-dir -r beck-end/requirements.txt

# Copia arquivos estáticos explicitamente (corrige erro Railway)
COPY beck-end/ ./beck-end/
COPY config.js ./
COPY shared.css ./
COPY clientes.css ./
COPY painel.css ./
COPY painel-cliente.css ./
COPY login.css ./
COPY formulario.css ./
COPY index.html ./
COPY login.html ./
COPY clientes.html ./
COPY painel.html ./
COPY painel-cliente.html ./
COPY formulario.html ./
COPY parametros.html ./
COPY suporte-zap.html ./

# Evita problemas de buffer
ENV PYTHONUNBUFFERED=1

# Expose port
EXPOSE 8000

# Comando do container
CMD ["sh", "-c", "cd /app/beck-end && uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
