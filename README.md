# 🚀 Antigravity Financial Oracle

Plataforma avançada de análise financeira com dados de mercado em tempo real, desenvolvida com **FastAPI**, **Oracle Database** (XE/23ai) e **Redis**.

---

## ✨ Características

- ✅ **Arquitetura Enterprise**: Integrado com Oracle Database para persistência robusta.
- ✅ **Segurança Multicamadas**: 
  - Autenticação JWT com chaves de 256 bits.
  - Hashes de senha via `bcrypt`.
  - Docker rodando com usuário não-root (non-root privileges).
- ✅ **Rate Limiting Intelligence**: Proteção contra força bruta no login via Redis (5 tentativas / 15 min).
- ✅ **Painel Administrativo**: Sistema de aprovação de novos usuários integrado.
- ✅ **Visualização Ativa**: Dashboard moderno com gráficos interativos via Chart.js e normalização base 100.
- ✅ **Infraestrutura Otimizada**: Docker Multi-stage builds e limites de recursos (CPU/RAM).

---

## 🛠️ Stack Tecnológica

| Camada | Tecnologia |
| :--- | :--- |
| **Backend** | Python 3.11+, FastAPI, Uvicorn |
| **Banco de Dados** | Oracle XE 21-slim (Pronto para 23ai) |
| **Caching/Security** | Redis 7.2 |
| **Frontend** | Jinja2, Vanilla CSS/JS, Chart.js |
| **DevOps** | Docker, Docker Compose (Otimizado) |

---

## 📦 Configuração e Instalação

### 1. Requisitos Prévios
- **Docker** e **Docker Compose** (Desejável)
- OU **Python 3.11+** e **Cliente Oracle** instalado localmente.

### 2. Variáveis de Ambiente
Crie um arquivo `.env` na raiz do projeto baseado no exemplo abaixo:

```env
# Oracle XE Database
ORACLE_HOST=oracle
ORACLE_SYS_PASSWORD=SuaSenhaSistema123
ORACLE_APP_USER=antigravity
ORACLE_APP_PASSWORD=SenhaAppSegura123
ORACLE_SERVICE=XEPDB1

# Redis
REDIS_URL=redis://redis:6379/0

# Financial Modeling Prep API
FMP_API_KEY=sua_chave_fmp_aqui

# App
APP_PORT=8000
APP_SECRET_KEY=gerar_chave_aleatoria_com_32_chars
APP_ADMIN_MAIL=admin@admin.com
APP_ADMIN_PWD=AdminSenhaForte123
```

---

## 🚀 Como Executar

### Via Docker (Recomendado)
A infraestrutura já está configurada com limites de recursos e healthchecks.

```powershell
docker compose up --build
```
A aplicação estará disponível em: `http://localhost:8000`

### Via Ambiente Local
1. **Ative o venv**: `.\venv\Scripts\Activate`
2. **Instale dependências**: `pip install -r requirements.txt`
3. **Execute**: `python -m uvicorn app.main:app --port 8000`

---

## 📂 Estrutura do Projeto

```
Antigravity_Financial_Oracle/
├── app/
│   ├── main.py             # Entrada da aplicação
│   ├── oracle_client.py    # Abstração de banco de dados
│   ├── rate_limit.py       # Lógica de proteção via Redis
│   ├── repositories/       # Queries SQL e acesso a dados
│   ├── routers/            # Endpoints da API e Rotas Web
│   └── templates/          # Interface do usuário (HTML)
├── Dockerfile              # Build multi-stage e usuário não-root
├── docker-compose.yml      # Definição de serviços e orquestração
└── .env                    # Segredos e configurações
```

---

## 🔐 Notas de Segurança
- Ao iniciar pela primeira vez, o sistema cria automaticamente um usuário administrador (definido no `.env`).
- **Otimização de Recursos**: O banco Oracle está limitado a 2 CPUs e 2GB de RAM via Docker Compose para garantir estabilidade do host.
- **JWT**: Utilize chaves secretas fortes geradas via `secrets.token_hex(32)`.

---

## 📄 Licença
Desenvolvido como um protótipo de alta performance para o ecossistema Oracle.

**Antigravity Financial Oracle** - *Estabilidade e Performance em Dados Financeiros.*
