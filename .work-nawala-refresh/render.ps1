$ErrorActionPreference='Stop'
$refreshWord=New-Object -ComObject Word.Application
$refreshWord.Visible=$false
$refreshWord.DisplayAlerts=0
try {
  $refreshPath=Join-Path $PSScriptRoot 'NAWALA-Pembaruan-Tampilan-2026-12-13.docx'
  $refreshDoc=$refreshWord.Documents.Open($refreshPath,$false,$false)
  $refreshDoc.Repaginate()
  $refreshDoc.ExportAsFixedFormat((Join-Path $PSScriptRoot 'NAWALA-Pembaruan-Tampilan-2026-12-13.pdf'),17)
  Write-Output ('Halaman: '+$refreshDoc.ComputeStatistics(2))
  $refreshDoc.Close(0)
} finally { $refreshWord.Quit() }
