# Roda a sincronizacao Age -> Supabase (chamado pelo Agendador de Tarefas).
# Tenta ate 3 vezes (5 min entre elas) e grava tudo em backend\logs\sincronizacao.log
$ErrorActionPreference = "Continue"
$backend = Split-Path -Parent $PSScriptRoot
$python  = Join-Path $backend ".venv\Scripts\python.exe"
$pasta   = Join-Path $backend "logs"
$log     = Join-Path $pasta "sincronizacao.log"
New-Item -ItemType Directory -Force -Path $pasta | Out-Null

# log nao cresce para sempre: passou de 1 MB, guarda o antigo como .old
if ((Test-Path $log) -and ((Get-Item $log).Length -gt 1MB)) { Move-Item -Force $log "$log.old" }

function Anotar($texto) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $texto" | Add-Content -Encoding UTF8 $log }

if (-not (Test-Path $python)) { Anotar "ERRO: nao achei $python (crie o .venv e instale o requirements.txt)"; exit 2 }

Set-Location $backend
$env:PYTHONIOENCODING = "utf-8"
for ($t = 1; $t -le 3; $t++) {
    Anotar "tentativa $t"
    $saida = & $python -m app.scripts.sincronizar 2>&1 | Out-String
    $codigo = $LASTEXITCODE
    Anotar ($saida.Trim())
    if ($codigo -eq 0) { Anotar "OK"; exit 0 }
    Anotar "falhou (codigo $codigo)"
    if ($t -lt 3) { Start-Sleep -Seconds 300 }
}
Anotar "DESISTI: 3 falhas seguidas. O catalogo continua com os dados do dia anterior."
exit 1
