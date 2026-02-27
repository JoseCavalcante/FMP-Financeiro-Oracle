# ⚡ AÇÕES NECESSÁRIAS - Pós-Otimização Docker & Oracle

As melhorias de infraestrutura e segurança foram aplicadas. Siga os passos abaixo para garantir que o ambiente opere com máxima eficiência.

---

## 🔒 1. Segurança de Credenciais
Você deve atualizar suas chaves e senhas no arquivo [`.env`](file:///c:/Projetos/Antigravity_Financial_Oracle/.env).

- [ ] **APP_SECRET_KEY**: Já geramos uma nova chave de 256 bits via script. **Não a compartilhe**.
- [ ] **Admin Password**: Altere a senha padrão do admin no primeiro login para algo complexo.
- [ ] **Oracle Passwords**: Garanta que `ORACLE_SYS_PASSWORD` siga políticas de senhas fortes.

---

## � 2. Reinicialização do Ambiente (Docker)
Como alteramos o `Dockerfile` e o `docker-compose.yml`, é necessário reconstruir as imagens:

1. **Derrube o ambiente atual:**
   ```powershell
   docker compose down
   ```
2. **Reconstrua com as novas otimizações (Multi-stage + Non-root):**
   ```powershell
   docker compose up --build -d
   ```

---

## 🛠️ 3. Manutenção de Dados
- **Persistência**: Verifique se a pasta `oracle_data` foi criada na raiz. Ela contém seus dados do banco Oracle. **Nunca delete esta pasta** sem backup se houver dados importantes.
- **FMP API**: Monitore o uso da API Financial Modeling Prep em seu dashboard oficial para evitar suspensão por limite de créditos.

---

## 🔍 4. Verificação de Saúde
Após reiniciar, valide se a segurança está ativa:

- **Check Non-Root**:
  ```powershell
  docker exec antigravity_oracle_app whoami
  ```
  *(Deve retornar `appuser`)*

- **Check Resources**:
  ```powershell
  docker stats
  ```
  *(Verifique se os limites de CPU e RAM estão sendo respeitados)*

---
**Dúvidas?** Consulte o `walkthrough.md` na pasta do assistente ou o `ARCHITECTURE.md` na raiz.
