# ⚡ COMECE AQUI - Antigravity Financial Oracle

Bem-vindo à nova versão do projeto, agora baseada em uma arquitetura enterprise com **Oracle Database** e orquestração **Docker** otimizada.

---

## 🎯 Inicialização Rápida (Recomendado)

A melhor forma de começar é usando o **Docker Compose**, que já configura o Oracle XE e o Redis com os limites de hardware corretos.

```powershell
# 1️⃣ Inicie o ambiente
docker compose up --build -d

# 2️⃣ Verifique a saúde dos serviços
docker ps
# Aguarde até que o Oracle apareça como (healthy)

# 3️⃣ Acesse o Dashboard
# http://localhost:8000
```

---

## 🔐 Credenciais de Acesso:
- **Email de Admin:** `admin@admin.com`
- **Senha Padrão:** `Admin@123456`

> [!IMPORTANT]
> A chave secreta do JWT (`APP_SECRET_KEY`) agora é gerada aleatoriamente no seu arquivo [`.env`](file:///c:/Projetos/Antigravity_Financial_Oracle/.env) para máxima segurança.

---

## 🏗️ Status da Infraestrutura:

| Componente | Status | Tecnologia |
| :--- | :--- | :--- |
| **Banco de Dados** | ✅ Ativo | Oracle XE 21-slim |
| **Segurança** | ✅ Endurecida | Non-root containers |
| **Performance** | ✅ Otimizada | Resource Limits (CPU/RAM) |
| **Rate Limit** | ✅ Protegido | Redis 7.2 |

---

## 📖 Próximos Passos & Documentação:

Se você é novo no projeto ou precisa de detalhes, estes são os guias essenciais:

1.  **[`QUICKSTART.md`](file:///c:/Projetos/Antigravity_Financial_Oracle/QUICKSTART.md)** - Guia passo a passo para execução local ou Docker.
2.  **[`ARCHITECTURE.md`](file:///c:/Projetos/Antigravity_Financial_Oracle/ARCHITECTURE.md)** - Como os dados fluem do Oracle para o Dashboard.
3.  **[`ACTION_REQUIRED.md`](file:///c:/Projetos/Antigravity_Financial_Oracle/ACTION_REQUIRED.md)** - Ações recomendadas pós-instalação.

---
**Pronto para transformar dados em inteligência financeira? Inicie o Docker e bons lucros! 🚀📈**
