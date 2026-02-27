# 🔧 Guia de Solução de Problemas (Troubleshooting)

Este guia ajuda a diagnosticar e resolver falhas comuns no ambiente **Antigravity Financial Oracle**.

---

## 🏦 1. Erros do Oracle Database

### ❌ `ORA-12170: TNS:Connect timeout occurred`
- **Causa:** O banco de dados Oracle ainda está iniciando ou o host está incorreto.
- **Solução:** 
  1. Verifique se o container está saudável: `docker ps`.
  2. Aguarde entre 2 a 5 minutos após o `docker compose up`. O Oracle XE é pesado e demora para liberar a porta 1521.
  3. No Docker, use `ORACLE_HOST=oracle`. No local, use `localhost`.

### ❌ `ORA-01017: invalid username/password; logon denied`
- **Causa:** Credenciais em seu `.env` não coincidem com as do banco.
- **Solução:** Verifique `ORACLE_APP_USER` e `ORACLE_APP_PASSWORD`. Se alterou após o primeiro build, pode ser necessário recriar o volume: `docker compose down -v`.

---

## 📦 2. Problemas com Docker

### ❌ `Permission Denied` ao rodar a aplicação
- **Causa:** O container está tentando gravar em pastas sem permissão devido ao usuário `appuser`.
- **Solução:** Garanta que a pasta do projeto tem permissões de leitura/escrita para o Docker. Em sistemas Linux/Mac, execute `chmod -R 777 oracle_data`.

### ❌ Container morrendo com `Exit Code 137`
- **Causa:** **Out Of Memory (OOM)**. O host não tem RAM suficiente para os limites impostos.
- **Solução:** Aumente a RAM disponível no Docker Desktop para pelo menos 4GB ou reduza os limites no `docker-compose.yml`.

---

## 🔐 3. Segurança e Autenticação

### ❌ Login falha mesmo com senha correta
- **Causa:** A `APP_SECRET_KEY` foi alterada e os tokens antigos tornaram-se inválidos, ou o hash no banco foi gerado com regras antigas.
- **Solução:** 
  1. Limpe os cookies do navegador.
  2. Execute `.\test_login.bat` para validar o hash atual do administrador.

### ❌ `Error 10061 connecting to redis:6379`
- **Causa:** O container Redis não subiu ou o nome do host no `.env` está errado.
- **Solução:** No Docker, use `REDIS_URL=redis://redis:6379/0`.

---

## � 4. Dashboard e Gráficos

### ❌ Gráfico não carrega ou aparece vazio
- **Causa:** A `FMP_API_KEY` pode estar inválida ou o limite de requisições gratuitas foi atingido.
- **Solução:** 
  1. Verifique os logs do app: `docker compose logs -f app`.
  2. Procure por erros da API Financial Modeling Prep.

---

## �️ Ferramentas de Diagnóstico

Se o problema persistir, execute os diagnósticos automáticos:

1. **Saúde Geral:** `docker compose ps`
2. **Logs em Tempo Real:** `docker compose logs -f`
3. **Teste de Login e Banco:** `python test_login.py`

---
**Ainda com problemas?** Verifique o `ARCHITECTURE.md` para entender as dependências entre os serviços.
