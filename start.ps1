# 🚀 Antigravity Financial Oracle - Start Script (PowerShell)

Clear-Host
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "🚀 Antigravity Financial Oracle - Start Script" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# 1. Verifica arquivo .env
Write-Host "[1/3] Verificando ambiente..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Write-Host "[ERROR] Arquivo .env nao encontrado!" -ForegroundColor Red
    Write-Host "        Copie o .env.example para .env e configure as senhas." -ForegroundColor Gray
    Read-Host "`nPressione Enter para sair"
    exit
}
Write-Host "[OK] Arquivo .env detectado." -ForegroundColor Green

# 2. Menu de Escolha
Write-Host "`n[2/3] Escolha o modo de execucao:" -ForegroundColor Yellow
Write-Host "------------------------------------------------------------" -ForegroundColor Gray
Write-Host "1. Docker Total (App + Oracle + Redis) - RECOMENDADO"
Write-Host "2. Dev Local (App via Python + DB via Docker) - Debug Mode"
Write-Host "3. Sair"
Write-Host "------------------------------------------------------------" -ForegroundColor Gray

$choice = Read-Host "Selecione uma opcao (1-3)"

switch ($choice) {
    "1" {
        Write-Host "`n[3/3] Iniciando cluster Docker..." -ForegroundColor Yellow
        docker compose up --build -d
        Write-Host "`n============================================================" -ForegroundColor Cyan
        Write-Host "✓ Tudo pronto! Acesse: http://localhost:8000" -ForegroundColor Green
        Write-Host "  Para ver os logs: docker compose logs -f app" -ForegroundColor Gray
        Write-Host "============================================================" -ForegroundColor Cyan
    }
    "2" {
        Write-Host "`n[3/3] Garantindo Banco de Dados e Redis no Docker..." -ForegroundColor Yellow
        docker compose up -d oracle redis
        
        Write-Host "`n[DEBUG] Verificando ambiente virtual..." -ForegroundColor Gray
        if (Test-Path "venv\Scripts\Activate.ps1") {
            . "venv\Scripts\Activate.ps1"
        }
        else {
            Write-Host "[WARN] Criando venv..." -ForegroundColor Yellow
            python -m venv venv
            . "venv\Scripts\Activate.ps1"
            pip install -r requirements.txt
        }

        Write-Host "`n🚀 Iniciando FastAPI localmente..." -ForegroundColor Green
        Write-Host "============================================================" -ForegroundColor Cyan
        python -m uvicorn app.main:app --reload --port 8000
    }
    "3" {
        exit
    }
    default {
        Write-Host "[ERROR] Opcao invalida." -ForegroundColor Red
    }
}
