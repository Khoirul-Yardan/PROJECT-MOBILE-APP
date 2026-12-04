# Menyalakan web + Mastra (Docker) dan bridge Claude di laptop.
#   powershell -ExecutionPolicy Bypass -File mastra-test\jalankan.ps1
# -TanpaClaude : hanya Docker; Chat Mastra membalas petunjuk menyalakan bridge.
param([ValidateSet('haiku','sonnet','opus')][string]$Model = 'sonnet', [int]$Menit = 480, [switch]$TanpaClaude, [switch]$Bangun)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent

function Test-Port($port) { [bool](Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) }

# Bridge dinyalakan lebih dulu: pada pemakaian pertama ia membuat token di .env.
if (-not $TanpaClaude) {
  if (Test-Port 4113) { Write-Host 'Bridge Claude sudah menyala (port 4113).' }
  else {
    Start-Process python -ArgumentList @("`"$PSScriptRoot\scripts\claude_bridge.py`"", '--model', $Model, '--minutes', $Menit) -WindowStyle Minimized
    $batas = (Get-Date).AddSeconds(20)
    while (-not (Test-Port 4113)) {
      if ((Get-Date) -gt $batas) { throw 'Bridge Claude gagal menyala. Jalankan scripts\claude_bridge.py untuk melihat galatnya.' }
      Start-Sleep -Milliseconds 500
    }
    Write-Host "Bridge Claude menyala $Menit menit (jendela diminimalkan; tutup jendelanya untuk berhenti)."
  }
}

$composeArgs = @('compose', '-f', "$root\web\docker-compose.yml", '--profile', 'mastra', 'up', '-d')
if ($Bangun) { $composeArgs += '--build' }
& docker @composeArgs web relay mastra
if ($LASTEXITCODE -ne 0) { throw 'docker compose gagal.' }

$batas = (Get-Date).AddMinutes(3)
do {
  Start-Sleep -Seconds 3
  try { $sehat = Invoke-RestMethod 'http://localhost:8090/mastra/ai-hub/health' -TimeoutSec 5 } catch { $sehat = $null }
  if ((Get-Date) -gt $batas) { throw 'Mastra belum siap dalam 3 menit. Lihat: docker logs web-mastra-1' }
} until ($sehat.ok)
Write-Host "Siap. Web: http://localhost:8090  |  LLM: $($sehat.llm)  |  bridge Claude: $($sehat.bridge)"
