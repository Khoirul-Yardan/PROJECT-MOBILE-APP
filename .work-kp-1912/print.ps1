$ErrorActionPreference='Stop'
$w=New-Object -ComObject Word.Application
try {
 $w.Visible=$false
 $w.DisplayAlerts=0
 $d=$w.Documents.Open((Join-Path $PSScriptRoot 'print.docx'),$false,$true,$false)
 $d.Repaginate()
 Write-Output $d.ComputeStatistics(2)
 $d.ExportAsFixedFormat((Join-Path $PSScriptRoot 'print.pdf'),17,$false,0,3,1,45,0,$false,$false,0,$false,$false,$false)
 Write-Output 'done'
} finally {
 if($d){$d.Close(0)}
 $w.Quit()
}
