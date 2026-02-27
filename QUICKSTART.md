# 🚀 QUICKSTART - Antigravity Financial Oracle

Siga este guia para subir a aplicação em menos de 2 minutos utilizando Docker.

---

## 1️⃣ Configuração Automática (Docker)

Esta é a forma recomendada para garantir que o Oracle e o Redis funcionem sem conflitos de instalação local.

```powershell
# 1. Clone o repositório e entre na pasta
# 2. Garanta que seu .env tenha as credenciais Oracle e FMP_API_KEY
# 3. Suba o cluster
docker compose up --build -d
```

---

## 2️⃣ Acesso e Credenciais

Após os containers subirem, a aplicação estará disponível em:
👉 **[http://localhost:8000](http://localhost:8000)**

**Login Administrador Padrão:**
- **Email:** `admin@admin.com`
- **Senha:** `Admin@123456`
*(⚠️ Recomendação: Altere a senha no primeiro login)*

---

## 3️⃣ Verificação de Saúde

Para garantir que tudo está rodando sob as novas camadas de segurança e performance:

**A aplicação está rodando com usuário seguro (non-root)?**
```powershell
docker exec antigravity_oracle_app whoami
# Saída esperada: appuser
```

**O Oracle está saudável?**
```powershell
docker ps
# Verifique a coluna STATUS: deve aparecer (healthy) para antigravity_oracle
```

---

## �️ Execução Local (Alternativa)

Se preferir rodar sem Docker:
1. **Ative o venv**: `.\venv\Scripts\Activate`
2. **Instale dependências**: `pip install -r requirements.txt`
3. **Configure seu .env**: Mude `ORACLE_HOST` para `localhost`.
4. **Inicie**: `python -m uvicorn app.main:app --port 8000`

---
**Próximos Passos:** 
Explore o Dashboard e adicione símbolos como `AAPL`, `BTCUSD` ou `EURUSD` para visualizar os gráficos normalizados. 📈
