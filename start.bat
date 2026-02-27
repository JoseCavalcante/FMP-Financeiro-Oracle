@echo off
setlocal
echo.
echo ============================================================
echo 🚀 Antigravity Financial Oracle - Start Script
echo ============================================================
echo.

REM Verifica se .env existe
echo [1/3] Verificando ambiente...
if not exist .env (
    echo [ERROR] Arquivo .env nao encontrado!
    echo         Copie o .env.example para .env e configure as senhas.
    pause
    exit /b 1
)
echo [OK] Arquivo .env detectado.

echo.
echo [2/3] Escolha o modo de execucao:
echo ------------------------------------------------------------
echo 1. Docker Total (App + Oracle + Redis) - Recomendado
echo 2. Dev Local (App via Python + DB via Docker) - Melhor para debug
echo 3. Sair
echo ------------------------------------------------------------
set /p choice="Selecione uma opcao (1-3): "

if "%choice%"=="1" goto DOCKER_TOTAL
if "%choice%"=="2" goto DEV_LOCAL
if "%choice%"=="3" goto EXIT
goto INVALID

:DOCKER_TOTAL
echo.
echo [3/3] Iniciando cluster Docker...
docker compose up --build -d
echo.
echo ============================================================
echo ✓ Tudo pronto! Acesse: http://localhost:8000
echo   Para ver os logs, use: docker compose logs -f app
echo ============================================================
pause
goto EXIT

:DEV_LOCAL
echo.
echo [3/3] Garantindo Banco de Dados e Redis no Docker...
docker compose up -d oracle redis
echo.
echo [DEBUG] Aguardando inicializacao do Oracle (pode levar alguns minutos)...

REM Ativa ambiente virtual
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo [WARN] Ambiente virtual nao encontrado. Criando...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)

echo.
echo 🚀 Iniciando FastAPI localmente...
echo ============================================================
python -m uvicorn app.main:app --reload --port 8000
goto EXIT

:INVALID
echo [ERROR] Opcao invalida.
pause
goto EXIT

:EXIT
exit /b 0
