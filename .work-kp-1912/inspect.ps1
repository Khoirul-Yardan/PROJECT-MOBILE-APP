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

$root.Current.Name
$url=Get-DocAddress
if($url -match 'docs.google.com/document/d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM/'){Write-Output 'TARGET OK'}
else{Write-Output 'No URL match'; Find-ControlsByType $root Edit | Select-Object -First 3 | ForEach-Object {$_.Current.Name}}
Find-ControlsByType $root Document | ForEach-Object {$_.Current.Name}
Find-ControlsByType $root Button | Where-Object {$_.Current.Name -match 'Editing|edit mode|Mengedit|Pengeditan|DOCX|Request edit|Minta akses|Lihat saja|View only|Hanya lihat'} | ForEach-Object {$_.Current.Name}
$docElement=Find-ControlsByType $root Document | Select-Object -First 1
if($url -match 'docs.google.com/document/d/1aXju1zdiz6oD2Vrh0EJMdKpZaV8qWgQS6mImCPNPjIM/'){
 Find-ControlsByType $docElement Button | Select-Object -First 55 | ForEach-Object {$_.Current.Name}
 Find-ControlsByType $docElement ComboBox | ForEach-Object {$_.Current.Name}
}
