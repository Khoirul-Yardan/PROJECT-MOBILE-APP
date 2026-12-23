$ErrorActionPreference='Stop'
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try{
foreach($f in Get-ChildItem .work/new/*.docx){
 $doc=$word.Documents.Open($f.FullName,$false,$true,$false)
 try{$doc.ExportAsFixedFormat([IO.Path]::ChangeExtension($f.FullName,'pdf'),17)}finally{$doc.Close(0)}
}
}finally{$word.Quit()}
