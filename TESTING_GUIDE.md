# 🧪 Guia de Testes Técnicos - Antigravity Financial Oracle

Siga este roteiro para validar a integridade da infraestrutura, segurança e funcionalidades da plataforma.

---

## 🛠️ 1. Validação de Infraestrutura (Docker)

### 1.1 Isolamento de Privilégios
**Objetivo:** Garantir que a aplicação não roda como root.
1. Execute: `docker exec antigravity_oracle_app whoami`
2. **Resultado Esperado:** A saída deve ser `appuser`.

### 1.2 Limites de Recursos
**Objetivo:** Validar o controle de CPU e RAM.
1. Execute: `docker stats --no-stream`
2. **Resultado Esperado:** Verifique se os limites (ex: 1GB para o app, 2GB para Oracle) estão configurados conforme o `docker-compose.yml`.

---

## 🏦 2. Banco de Dados (Oracle XE)

### 2.1 Persistência de Dados
**Objetivo:** Validar se os dados sobrevivem ao restart.
1. Crie um usuário ou salve um preço.
2. Reinicie o container: `docker compose restart oracle`.
3. Verifique se os dados ainda estão presentes.
4. **Resultado Esperado:** Pasta `oracle_data` na raiz deve conter os arquivos `.dbf` atualizados.

### 2.2 Pool de Conexões
**Objetivo:** Validar a inicialização do `oracledb`.
1. Verifique os logs do app: `docker compose logs app`.
2. **Resultado Esperado:** "✓ Pool de conexões Oracle iniciado" e mensagens de criação de tabelas.

---

## 🔐 3. Segurança e Autenticação

### 3.1 Integridade da APP_SECRET_KEY
**Objetivo:** Garantir que o segredo JWT é robusto.
1. Verifique o arquivo `.env`.
2. **Resultado Esperado:** A chave deve possuir 64 caracteres hexadecimais (256 bits).

### 3.2 Rate Limit (Brute Force)
**Objetivo:** Validar bloqueio temporário via Redis.
1. Tente logar com a senha errada 6 vezes seguidas.
2. **Resultado Esperado:** Na 6ª tentativa, deve aparecer "Muitas tentativas. Tente novamente em X segundos".

---

## 📈 4. Dashboard e Dados Reais

### 4.1 Busca de Ativos (FMP API)
**Objetivo:** Validar integração externa.
1. Selecione um símbolo (ex: `AAPL`) e clique em "Atualizar".
2. **Resultado Esperado:** Gráfico renderiza com dados históricos reais.

### 4.2 Cache de Preços
**Objetivo:** Evitar consultas excessivas à API externa.
1. Selecione o mesmo símbolo logo em seguida.
2. **Resultado Esperado:** O console do servidor deve exibir "✓ Dados de AAPL já estão atualizados" (carregamento instantâneo via Oracle).

---

## 🧪 5. Automação de Ckeckup

Para um teste rápido de saúde do sistema, utilize os scripts prontos:

- **Windows (CMD/Powershell):** `.\test_login.bat`
- **Manual (Python):** `python test_login.py`

---
**Status dos Testes:** 
- [ ] Conexão Oracle
- [ ] Segurança JWT
- [ ] Redis Rate Limit
- [ ] Dashboard Real-time
