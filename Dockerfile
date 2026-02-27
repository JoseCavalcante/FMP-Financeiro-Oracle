# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /app

# Variáveis para evitar que o python grave compilados .pyc e jogue buffer na saída (melhor para logs)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instala ferramentas básicas de compilação (para GCC e afins se alguma lib Python precisar compilar debaixo do capô)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Instala no modo "user" (no diretório /root/.local temporariamente)
# Usar --no-warn-script-location para evitar logs desnecessários no build
RUN pip install --user --no-cache-dir --no-warn-script-location -r requirements.txt


# Stage 2: Imagem Final (Muito mais leve)
FROM python:3.11-slim

WORKDIR /app

# Variáveis do Python replicadas na imagem final
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Adicionar o .local/bin do root no PATH (onde os binários das libs Python como uvicorn foram instalados)
ENV PATH="/root/.local/bin:${PATH}"

# Instala a dependência fundamental para conexão nativa do Oracle (libaio1) via driver C e o curl
# O libaio1 é estritamente necessário em Linux x86 para as bibliotecas cliente da Oracle
RUN apt-get update && \
    (apt-get install -y --no-install-recommends libaio1 || apt-get install -y --no-install-recommends libaio1t64) && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

# Copia os pacotes python compilados do stage 1 (builder) na pasta padrão de Instalações Global (--user install no root)
COPY --from=builder /root/.local /root/.local

# Copia o código fonte do App por completo
COPY . .

# Usamos a rede principal para expor a porta desejada no container
EXPOSE 8000

# Iniciando a API
# O CMD roda o array diretamente, não invoca um subshel ("sh", "-c"), o que garante que o PID 1 seja a aplicação Python,
# o qual processará comandos do host de forma muito mais responsiva (sinais de STOP).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
