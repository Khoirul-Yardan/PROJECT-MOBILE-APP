# Hanya membaca informasi paket dan perangkat. Tidak memasang atau menghapus aplikasi.
param([string]$Serial)
$ErrorActionPreference = 'Stop'
$sdk = if ($env:ANDROID_HOME) { $env:ANDROID_HOME } else { "$env:LOCALAPPDATA\Android\sdk" }
$adb = Join-Path $sdk 'platform-tools\adb.exe'
$apk = Join-Path $PSScriptRoot '..\..\NAWALA.apk'
$checksum = Join-Path $PSScriptRoot '..\..\landingpage\public\NAWALA.sha256'
if ((Get-FileHash $apk).Hash -ne ((Get-Content $checksum) -split '\s+')[0]) {
    throw 'APK lokal berbeda dari paket unduhan.'
}
Write-Output 'SHA-256 cocok dengan APK landing page.'
$target = @()
if ($Serial) { $target = @('-s', $Serial) }
& $adb @target get-state
if ($LASTEXITCODE) { throw 'Hubungkan satu ponsel uji melalui USB debugging atau tentukan -Serial.' }
foreach ($prop in 'ro.build.version.release','ro.build.version.sdk','ro.product.cpu.abilist') {
    $value = & $adb @target shell getprop $prop
    Write-Output "$prop = $value"
}
& $adb @target shell df -h /data
& $adb @target shell dumpsys package com.aihub.ai_hub | Select-String 'versionCode=|versionName='
