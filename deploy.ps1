# deploy.ps1 — Script de deploy para o servidor remoto
# Uso: .\deploy.ps1 -Server "root@SEU_IP" [-Port 22]
# Exemplo: .\deploy.ps1 -Server "root@srv1400311"

param(
    [Parameter(Mandatory=$true)]
    [string]$Server,    # ex: root@192.168.1.100

    [int]$Port = 22,

    [string]$RemotePath = "/root/images/antigravity_financial_oracle"
)

$ErrorActionPreference = "Stop"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " Antigravity Financial Oracle — Deploy" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Arquivos a enviar
$files = @(
    "docker-compose.yml",
    ".env",
    "redis.conf"
)

Write-Host "📦 Enviando arquivos para $Server`:$RemotePath ..." -ForegroundColor Yellow

# Cria o diretório remoto se não existir
ssh -p $Port $Server "mkdir -p $RemotePath"

# Copia os arquivos via SCP
foreach ($file in $files) {
    if (Test-Path $file) {
        Write-Host "  → $file" -ForegroundColor Gray
        scp -P $Port $file "${Server}:${RemotePath}/${file}"
    } else {
        Write-Warning "  ⚠️  Arquivo não encontrado: $file (pulando)"
    }
}

Write-Host ""
Write-Host "🚀 Subindo containers no servidor..." -ForegroundColor Yellow

# Executa docker compose up no servidor
ssh -p $Port $Server @"
cd $RemotePath
echo '--- Parando containers antigos ---'
docker compose down --remove-orphans 2>/dev/null || true
echo '--- Subindo containers ---'
docker compose up -d
echo '--- Status ---'
docker compose ps
"@

Write-Host ""
Write-Host "✅ Deploy concluído!" -ForegroundColor Green
Write-Host "   Acesse: http://$($Server.Split('@')[-1]):8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Para ver os logs:" -ForegroundColor Gray
Write-Host "  ssh $Server 'cd $RemotePath && docker compose logs -f app'" -ForegroundColor Gray
