# 🔍 Checklist de Verificação - Antigravity Financial Oracle

Use este checklist para garantir que todos os componentes enterprise estão operacionais.

---

## ✅ Infraestrutura Docker
- [x] `Dockerfile` configurado com Multi-stage build.
- [x] Aplicação rodando como `appuser` (não-root).
- [x] `docker-compose.yml` com limites de CPU/Memória.
- [x] Healthchecks ativos para Oracle e Redis.
- [ ] Volumes do Oracle persistidos corretamente em `oracle_data`.

---

## ✅ Configuração do Ambiente (.env)
- [x] `ORACLE_HOST` configurado como `oracle` (para Docker) ou `localhost`.
- [x] `ORACLE_SYS_PASSWORD` definida.
- [x] `ORACLE_APP_USER` e `ORACLE_APP_PASSWORD` configurados.
- [x] `REDIS_URL` aponta para o serviço correto.
- [x] `APP_SECRET_KEY` é uma chave aleatória de 256 bits.
- [x] `FMP_API_KEY` válida vinculada.

---

## ✅ Banco de Dados Oracle
- [x] Pool de conexões assíncronas iniciado (`oracledb`).
- [x] Tabela `USERS` criada com Identity Column.
- [x] Tabela `PRICES` criada com Unique Constraint (symbol, date).
- [ ] Backup de `oracle_data` configurado.

---

## ✅ Segurança e Proteção
- [x] Hashes de senha via `bcrypt` verificados.
- [x] Rate Limit de 5 tentativas em 15 minutos via Redis.
- [x] Cookies de sessão configurados como HTTP-only e Secure.
- [x] Usuários pendentes exigem aprovação manual do Admin.

---

## ✅ Funcionalidades do Dashboard
- [ ] Busca de símbolos integrada com FMP API.
- [ ] Cache de preços no Oracle funcionando (evita chamadas duplicadas à API).
- [ ] Normalização Base 100 renderizando corretamente no Chart.js.
- [ ] Filtro de períodos (30, 90, 180, 365 dias) operacional.

---

## ✅ Documentação Otimizada
- [x] `README.md` reflete a stack Oracle.
- [x] `ARCHITECTURE.md` detalha o fluxo de dados e segurança.
- [x] `implementation_plan.md` em dia com as últimas mudanças.

---

## 🚀 Próximos Passos (IA)
- [ ] Validar migração para imagem `gvenzl/oracle-free:23-slim`.
- [ ] Testar `VECTOR` columns para busca semântica.
- [ ] Implementar agente LangChain para consultas SQL naturais.

---
**Status Atual**: 🛠️ Infraestrutura e Core OK. Pronto para expansão de IA.
