# 🏗️ Arquitetura do Sistema - Antigravity Financial Oracle

Este documento detalha a arquitetura técnica e o fluxo de dados da plataforma **Antigravity Financial Oracle**, focada em alta performance e segurança enterprise.

---

## 📊 Visão Geral da Infraestrutura

A aplicação é orquestrada via Docker Compose, garantindo isolamento e limites de recursos para cada componente.

```mermaid
graph TD
    User((Usuário)) -->|HTTP/JWT| API[FastAPI + Uvicorn]
    
    subgraph "Docker Container Cluster"
        API -->|cx_Oracle/oracledb| Oracle[(Oracle XE 21-slim)]
        API -->|Async Redis| Cache[Redis 7.2]
    end
    
    API -->|REST| FMP[Financial Modeling Prep API]
    
    Oracle -.->|Suportado| O23[Oracle 23ai - Vector Search]
```

---

## 🔄 Fluxo de Dados Críticos

### 1. Engine de Preços (Market Data)
1. O usuário solicita símbolos (ex: `AAPL`, `BTCUSD`).
2. O `PriceService` consulta o **Oracle Database**.
3. Se os dados não existirem ou estiverem obsoletos (> 24h):
   - A aplicação consome a API externa (FMP).
   - O `PriceRepository` persiste os novos registros no Oracle.
4. Os dados são normalizados (Base 100) antes de serem enviados ao frontend.

### 2. Segurança e Rate Limiting
- **Redis** atua como o componente de inteligência de proteção.
- Cada tentativa de login é registrada: `rate_limit:login:{email/IP}`.
- Após 5 falhas, o **Redis TTL** bloqueia novas tentativas por 15 minutos, protegendo contra força bruta.

---

## 🗂️ Camadas de Software (DDD Pattern)

| Camada | Responsabilidade | Arquivos Chave |
| :--- | :--- | :--- |
| **Presentation** | UI e Interação | `templates/`, `static/js/dashboard.js` |
| **API/Routing** | Endpoints e Validação | `routers/auth.py`, `routers/admin.py` |
| **Service** | Lógica de Negócio e Integração API | `services/prices.py` |
| **Repository** | Abstração de Dados (SQL Oracle) | `repositories/users.py`, `repositories/prices.py` |
| **Infrastr.** | Clientes e Drivers | `oracle_client.py`, `rate_limit.py`, `config.py` |

---

## 💾 Modelo de Dados (Oracle Dialect)

### Tabela `USERS`
Utiliza `NUMBER` para booleanos e `GENERATED ALWAYS AS IDENTITY` para IDs.
```sql
CREATE TABLE users (
    id            NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         VARCHAR2(255) UNIQUE NOT NULL,
    password_hash VARCHAR2(255) NOT NULL,
    is_admin      NUMBER(1) DEFAULT 0 NOT NULL,
    is_approved   NUMBER(1) DEFAULT 0 NOT NULL,
    created_at    TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL
);
```

---

## 🛡️ Segurança no Docker

A arquitetura de containerização foi endurecida para padrões de produção:
- **Non-Root Execution**: O container da aplicação não roda como `root`, mas como `appuser`.
- **Hard Resource Limits**: 
  - Oracle: 2.0 CPUs / 2GB RAM.
  - App: 1.0 CPUs / 1GB RAM.
- **Multi-Stage Build**: Redução da superfície de ataque ao remover ferramentas de compilação da imagem final.

---

## 🚀 Prontidão para IA (Future-Proof)
A escolha do **Oracle Database** permite que a arquitetura evolua para **Oracle 23ai** sem mudanças no código de cliente. Isso possibilita a implementação de:
- **Vector Search**: Armazenamento de embeddings de sentimentos financeiros.
- **RAG (Retrieval-Augmented Generation)**: Chatbots financeiros que consultam o banco de dados via busca semântica.

---
**Ultima Atualização:** Fevereiro 2026  
**Status:** Produção Permanente 🚀
