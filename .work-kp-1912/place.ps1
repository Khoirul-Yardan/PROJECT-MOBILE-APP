Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$proc=Get-Process -Id 12088
if($proc.ProcessName -ne 'chrome'){throw 'Chrome tidak ditemukan'}
$root=[System.Windows.Automation.AutomationElement]::FromHandle($proc.MainWindowHandle)
$tree=[System.Windows.Automation.TreeScope]::Descendants
function Find-ControlsByType($node,$kind){
 $cond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty,[System.Windows.Automation.ControlType]::$kind)
 $node.FindAll($tree,$cond)
}
function Get-DocAddress{
 $address=Find-ControlsByType $root Edit | Where-Object {$_.Current.Name -match 'Address and search|Alamat dan|Bilah alamat|Kolom URL|Address bar'} | Select-Object -First 1
 if($address){$address.GetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern).Current.Value}
}

$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type 'using System;using System.Runtime.InteropServices; public class CheckWin { [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hwnd); }'
function Send-KeysSafe($keys,$delay=500){
 for($trial=0;$trial -lt 15;$trial++){
  if([CheckWin]::GetForegroundWindow() -ne $proc.MainWindowHandle){
    [void]$sh.AppActivate($root.Current.Name)
    [void][CheckWin]::SetForegroundWindow($proc.MainWindowHandle)
    if($keys -eq '{ESC}' -and (Get-DocAddress) -match '1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM'){try{(Find-ControlsByType $root Document | Select-Object -First 1).SetFocus()}catch{}}
    Start-Sleep -Milliseconds 550
  }
  $addr=Get-DocAddress
  $ok=$addr -match '^(https://)?docs[.]google[.]com/document/(u/[0-9]+/)?d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM(/|$|[?])'
  if($ok -and [CheckWin]::GetForegroundWindow() -eq $proc.MainWindowHandle){break}
  Start-Sleep -Milliseconds 500
 }
 if($trial -ge 15){
  Write-Host ('active='+([CheckWin]::GetForegroundWindow() -eq $proc.MainWindowHandle)+' urlmatch='+$ok+' ID='+($addr -match '1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM')+' length='+$addr.Length+' key='+$keys)
  throw 'Wrong tab'
 }
 [Windows.Forms.SendKeys]::SendWait($keys)
 Start-Sleep -Milliseconds $delay
}
function Read-Selection{
 Send-KeysSafe '^a' 350
 [Windows.Forms.Clipboard]::Clear()
 Send-KeysSafe '^c' 1550
 $v=[Windows.Forms.Clipboard]::GetText()
 if(!$v){Start-Sleep -Seconds 2;$v=[Windows.Forms.Clipboard]::GetText()}
 return $v
}
function Get-Proof($label){
 curl.exe -fsSL --max-time 75 -o (Join-Path $PSScriptRoot "$label.docx") 'https://docs.google.com/document/d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM/export?format=docx&tab=t.0'
}
function Paste-File($name){
 $frag=[IO.File]::ReadAllText((Join-Path $PSScriptRoot "$name.html"))
 $header="Version:0.9`r`nStartHTML:{0:D10}`r`nEndHTML:{1:D10}`r`nStartFragment:{2:D10}`r`nEndFragment:{3:D10}`r`n"
 $prefix='<html><body><!--StartFragment-->'
 $suffix='<!--EndFragment--></body></html>'
 $a=($header -f 0,0,0,0).Length
 $b=$a+$prefix.Length
 $c=$b+[Text.Encoding]::UTF8.GetByteCount($frag)
 $data=($header -f $a,($c+$suffix.Length),$b,$c)+$prefix+$frag+$suffix
 [Windows.Forms.Clipboard]::SetText($data,[Windows.Forms.TextDataFormat]::Html)
 Send-KeysSafe '^v' 1600
}
$action=$args[0]

if($action -eq 'restore'){
[void][CheckWin]::SetForegroundWindow($proc.MainWindowHandle)
Start-Sleep -Milliseconds 700
$sh=New-Object -ComObject WScript.Shell
[void]$sh.AppActivate($proc.Id)
Start-Sleep -Milliseconds 350
if((Get-DocAddress) -notmatch '1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM'){
 $tab=Find-ControlsByType $root TabItem | Where-Object {$_.Current.Name -match 'KERJA PRAKTEK.*Google'} | Select-Object -First 1
 if($tab){$tab.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select()}
 Start-Sleep -Seconds 2
}
Write-Output ('Correct address: '+((Get-DocAddress) -match '1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM')+' Foreground: '+([CheckWin]::GetForegroundWindow() -eq $proc.MainWindowHandle))
Send-KeysSafe '{ESC}'

function Get-SelectedPart{
 [Windows.Forms.Clipboard]::Clear()
 Send-KeysSafe '^c' 410
 return [Windows.Forms.Clipboard]::GetText()
}
function Find-Part($query){
 Send-KeysSafe '^f' 430
 Send-KeysSafe '^a' 100
 [Windows.Forms.Clipboard]::SetText($query)
 Send-KeysSafe '^v' 650
 Send-KeysSafe '{ESC}' 330
 return Get-SelectedPart
}
function Clean-Part($str){
 return (($str -replace '[\s\u200B\uFEFF]+',' ').Trim())
}
$slots=Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'slots.json') | ConvertFrom-Json
$txt=Read-Selection
if(!$txt.Contains('Maulana Chandra') -or !$txt.Contains('Rancang Bangun Aplikasi NAWALA') -or $txt.Length -lt 60000){throw 'Wrong report'}
$left=([regex]::Matches($txt,'Tempelkan file')).Count
Write-Output "Original layout, $left placeholders"
Send-KeysSafe '^{HOME}'
$matchesForSlots=@{}
foreach($entry in $slots){$matchesForSlots[(Clean-Part ($entry.placeholder+' '+$entry.oldDesc+' '+$entry.old))]=$entry}
while($left -gt 0){
 $entry=$slots[0]
 if($left -eq 0){break}

 Send-KeysSafe '^{HOME}' 340
 $got=Find-Part $entry.placeholder
 Write-Output ("Found "+$entry.id+" length "+$got.Length)
 if((Clean-Part $got) -ne $entry.placeholder){throw 'No exact match, no edit'}
 $wanted=Clean-Part ($entry.placeholder+' '+$entry.oldDesc+' '+$entry.old)
 Send-KeysSafe '{LEFT}' 130
 for($m=0;$m -lt 6;$m++){
  Send-KeysSafe '^+{DOWN}' 130
  $val=Get-SelectedPart
  $clean=Clean-Part $val
  if($clean -and $matchesForSlots.ContainsKey($clean)){
   $wanted=$clean
   $entry=$matchesForSlots[$clean]
   break
  }
  if(!$clean -or !$clean.StartsWith('[Tempelkan')){break}
 }
 if($clean -ne $wanted){Write-Output ("Expected "+$wanted.Length+" selected "+$clean.Length+" start "+$clean.Substring(0,[math]::Min(45,$clean.Length))+" last "+$clean.Substring([math]::Max(0,$clean.Length-38)));throw 'Selection mismatch'}
 if($val.EndsWith("`n") -or $val.EndsWith("`r")){
  Send-KeysSafe '+{LEFT}' 100
  $val=Get-SelectedPart
  if((Clean-Part $val) -ne $wanted){throw 'End mismatch'}
 }
 Paste-File ('fig'+$entry.id)
 Write-Host ('Inserted '+$entry.title)
 $left--
}
Send-KeysSafe '^{HOME}'
Start-Sleep -Seconds 18
}

$ts=[DateTime]::UtcNow.Ticks
$base='https://docs.google.com/document/d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM/export?format='
curl.exe -fsSL --max-time 120 -o (Join-Path $PSScriptRoot 'placed.docx') ($base+"docx&v=$ts")
curl.exe -fsSL --max-time 120 -o (Join-Path $PSScriptRoot 'placed.pdf') ($base+"pdf&v=$ts")
