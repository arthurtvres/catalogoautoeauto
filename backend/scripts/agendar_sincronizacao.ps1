# Cria (ou recria) a tarefa diaria de sincronizacao no Agendador de Tarefas do Windows.
# Uso, no PowerShell, dentro de backend:
#     .\scripts\agendar_sincronizacao.ps1                 (todo dia 06:30)
#     .\scripts\agendar_sincronizacao.ps1 -Hora "05:00"
# Nao precisa de administrador. Roda com o seu usuario, entao o usuario precisa estar logado.
param([string]$Hora = "06:30")

$nome   = "Catalogo Auto e Auto - sincronizar Age"
$script = Join-Path $PSScriptRoot "sincronizar_diario.ps1"

$acao = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$script`""
$gatilho = New-ScheduledTaskTrigger -Daily -At $Hora
$config = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1) -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $gatilho -Settings $config `
    -Description "Le produtos/preco/estoque do Age e atualiza o catalogo (Supabase)." -Force | Out-Null

Write-Host "Agendado: todo dia as $Hora. Se o PC estiver desligado nessa hora, roda assim que ligar."
Write-Host "Testar agora:  Start-ScheduledTask -TaskName '$nome'"
Write-Host "Ver o log diario:     Get-Content '$(Join-Path (Split-Path -Parent $PSScriptRoot) 'logs\sincronizacao.log')' -Tail 20"

# ---- 2) Botao "Atualizar agora" do site: olha a fila a cada minuto (sem abrir janela) ----
$backend  = Split-Path -Parent $PSScriptRoot
$pythonw  = Join-Path $backend ".venv\Scripts\pythonw.exe"
$nomeFila = "Catalogo Auto e Auto - atender botao Atualizar"
if (-not (Test-Path $pythonw)) { Write-Host "ATENCAO: nao achei $pythonw (crie o .venv e instale o requirements.txt)"; exit 2 }

$acaoFila = New-ScheduledTaskAction -Execute $pythonw -Argument "-m app.scripts.atender_pedidos" -WorkingDirectory $backend
$gatilhoFila = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval (New-TimeSpan -Minutes 1) -RepetitionDuration (New-TimeSpan -Days 3650)
$configFila = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1) -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName $nomeFila -Action $acaoFila -Trigger $gatilhoFila -Settings $configFila `
    -Description "Atende o botao Atualizar agora do catalogo (olha a fila a cada minuto)." -Force | Out-Null
Write-Host "Agendado: botao 'Atualizar agora' atendido em ate 1 minuto (PC ligado e com seu usuario logado)."
Write-Host "Log do botao:  Get-Content '$(Join-Path $backend 'logs\pedidos.log')' -Tail 20"
