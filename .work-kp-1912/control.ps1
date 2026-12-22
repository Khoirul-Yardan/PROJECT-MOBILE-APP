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
 for($trial=0;$trial -lt 5;$trial++){
  if([CheckWin]::GetForegroundWindow() -ne $proc.MainWindowHandle){[void]$sh.AppActivate($proc.Id);Start-Sleep -Milliseconds 400}
  $addr=Get-DocAddress
  $ok=$addr -match '^(https://)?docs[.]google[.]com/document/(u/[0-9]+/)?d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM(/|$|[?])'
  if($ok -and [CheckWin]::GetForegroundWindow() -eq $proc.MainWindowHandle){break}
  Start-Sleep -Milliseconds 500
 }
 if($trial -ge 5){
  Write-Host ('active='+([CheckWin]::GetForegroundWindow() -eq $proc.MainWindowHandle)+' urlmatch='+$ok+' ID='+($addr -match '1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM')+' length='+$addr.Length+' key='+$keys)
  throw 'Wrong tab'
 }
 [Windows.Forms.SendKeys]::SendWait($keys)
 Start-Sleep -Milliseconds $delay
}
function Read-Selection{
 Send-KeysSafe '^a'
 Send-KeysSafe '^c' 2400
 $txt=[Windows.Forms.Clipboard]::GetText()
 if(!$txt.Contains('Maulana Chandra Irawan') -or !$txt.Contains('NAWALA') -or !$txt.Contains('PENDAHULUAN')){throw 'No matching selection'}
 Write-Host ('Length='+$txt.Length+' Placeholders='+([regex]::Matches($txt,'Tempelkan file')).Count+' Test='+$txt.Contains('Uji tata letak NAWALA')+' Revised='+$txt.Contains('Dalam kerja praktik ini, tim mengembangkan'))
 return $txt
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
if($action -eq 'proof'){Get-Proof 'result';exit}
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
if($action -eq 'check'){Send-KeysSafe '^{HOME}';exit}
if($action -eq 'undo'){
 if($txt.Contains('Uji tata letak NAWALA') -or $txt.Contains('Dalam kerja praktik ini, tim mengembangkan')){Send-KeysSafe '^z' 4000}
 exit
}

if($action -eq 'apply'){
 if(([regex]::Matches($txt,'Tempelkan file')).Count -ne 13 -or !$txt.Contains('Nunggu Jadwal')){throw 'unexpected version'}
 $start=0
}elseif($action -eq 'resume'){
 $start=[int](Get-Content (Join-Path $PSScriptRoot 'step.txt'))+1
 if($start -lt 1 -or $start -gt 22 -or $txt.Contains('Tempelkan file')){throw 'unsafe resume'}
 Send-KeysSafe '^{END}'
}else{exit}
$files=@('part0','part1','part2','part3','part4','part5','part6','part7','part8','part9','part10','part11','part12','part13','part14','design0','design1','design2','part15','part16','part17','part18','part19')
for($n=$start;$n -lt 23;$n++){
 if($n -gt 0){Send-KeysSafe '^{ENTER}' 550}
 Paste-File $files[$n]
 $n | Set-Content (Join-Path $PSScriptRoot 'step.txt')
 Write-Host "Part $n"
 if($n -ge 11){Start-Sleep -Milliseconds 1200}
}
Start-Sleep -Seconds 9
Get-Proof 'result'
curl.exe -fsSL --max-time 75 -o (Join-Path $PSScriptRoot 'online.pdf') 'https://docs.google.com/document/d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM/export?format=pdf&tab=t.0'

