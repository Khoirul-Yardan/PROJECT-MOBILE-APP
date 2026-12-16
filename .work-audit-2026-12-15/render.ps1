$ErrorActionPreference = 'Stop'
$auditRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../Audit-PA-2026-12-15')).Path
$auditWord = New-Object -ComObject Word.Application
Write-Output 'Word ready'
$auditWord.Visible = $false
$auditWord.DisplayAlerts = 0
$auditWord.Options.BackgroundSave = $false
try {
 foreach ($auditName in @('NAWALA-D3-Revisi-Audit','Catatan-Audit')) {
  $auditDoc = $auditWord.Documents.Open((Join-Path $auditRoot ($auditName + '.docx')), $false, $false)
  Write-Output ('Opened ' + $auditName)
  try {
   if ($auditName -eq 'NAWALA-D3-Revisi-Audit') {
    Write-Output 'Updating indexes'
    $auditDoc.Fields.Update() | Out-Null
    Write-Output 'Indexes updated'
   }
   Write-Output 'Saving document'
   $auditDoc.Save()
   Write-Output 'Exporting PDF'
   $auditDoc.ExportAsFixedFormat((Join-Path $auditRoot ($auditName + '.pdf')),17)
   Write-Output ($auditName + ': ' + $auditDoc.ComputeStatistics(2) + ' pages, sections=' + $auditDoc.Sections.Count)
  } finally { $auditDoc.Close(0) }
 }
} finally { $auditWord.Quit(0) }
