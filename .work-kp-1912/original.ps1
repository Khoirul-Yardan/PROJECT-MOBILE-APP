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

$txt=Read-Selection
if($txt.Length -gt 10){throw 'Content changed'}
$prev=$txt.Length
for($j=1;$j -le 6;$j++){
 Send-KeysSafe '^z' 900
 $txt=Read-Selection
 $count=([regex]::Matches($txt,'Tempelkan file')).Count
 Write-Output "Undo $j len $($txt.Length) slots $count"
 if($count -eq 13 -and $txt.Contains('Nunggu Jadwal') -and $txt.Contains('Maulana Chandra')){
  if($txt.Contains('Uji tata letak NAWALA')){
   Send-KeysSafe '^z' 2500
   $baseText=Read-Selection
   if(!$baseText.Contains('Tempelkan file') -or $baseText.Length -lt 64000){Send-KeysSafe '^y' 2000}
   Write-Output "Base $($baseText.Length)"
  }
  break
 }
 if($txt.Length -gt 10){break}
 $prev=$txt.Length
}
Send-KeysSafe '^{HOME}'
Start-Sleep -Seconds 12
}
$ts=[DateTime]::UtcNow.Ticks
$base='https://docs.google.com/document/d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM/export?format='
curl.exe -fsSL --max-time 120 -o (Join-Path $PSScriptRoot 'basecheck.docx') ($base+"docx&v=$ts")
curl.exe -fsSL --max-time 120 -o (Join-Path $PSScriptRoot 'basecheck.pdf') ($base+"pdf&v=$ts")
