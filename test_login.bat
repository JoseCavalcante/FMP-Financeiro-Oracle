@echo off
setlocal
echo.
echo ============================================================
echo 🔍 Antigravity Financial Oracle - Teste de Conexao e Login
echo ============================================================
echo.

REM Verifica se .env existe
if not exist .env (
    echo [ERROR] Arquivo .env nao encontrado!
    echo         Configure seu banco Oracle no .env antes de testar.
    pause
    exit /b 1
)

REM Ativa ambiente virtual
echo [1/2] Ativando ambiente virtual...
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
    echo [OK] Ambiente virtual ativado.
) else (
    echo [ERROR] Ambiente virtual (venv) nao encontrado!
    echo         Execute o start.bat primeiro para configurar o ambiente.
    pause
    exit /b 1
)

echo.
echo [2/2] Executando validacao de credenciais...
echo ------------------------------------------------------------
echo [INFO] Sera verificado se o Admin existe no banco Oracle
echo        e se o hash da senha coincide com o configurado.
echo ------------------------------------------------------------
echo.

REM Executa o script de teste Python (ou comando direto se for teste simples)
if exist test_login.py (
    python test_login.py
) else (
    echo [WARN] Script test_login.py nao encontrado. 
    echo        Tentando validacao via comando direto...
    python -c "import asyncio; from app.repositories.users import user_repository; from app.oracle_client import oracle_client; async def run(): print('Tentando conectar ao Oracle...'); u = await user_repository.get_all_users(); print(f'Usuarios no banco: {len(u)}' if u else 'Nenhum usuario encontrado.'); await oracle_client.close(); asyncio.run(run())"
)

echo.
echo ============================================================
echo Verificacao concluida.
echo ============================================================
pause
exit /b 0
