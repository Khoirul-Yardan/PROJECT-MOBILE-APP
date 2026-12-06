$ErrorActionPreference = 'Stop'
$reportRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$reportPath = Join-Path $reportRoot 'Dokumentasi/Pengkajian-PA/Dokumentasi-Pengkajian-dan-Pengujian-PA.docx'
$reportPdf = [IO.Path]::ChangeExtension($reportPath, '.pdf')
$reportWord = $null
$reportDoc = $null
try {
    $reportWord = New-Object -ComObject Word.Application
    $reportWord.Visible = $false
    $reportWord.DisplayAlerts = 0
    $reportDoc = $reportWord.Documents.Open($reportPath, $false, $true)
    $reportDoc.Repaginate()
    Write-Output ('Pages: ' + $reportDoc.ComputeStatistics(2))
    $reportDoc.ExportAsFixedFormat($reportPdf, 17)
    Get-Item -LiteralPath $reportPdf | Select-Object FullName, Length
} finally {
    if ($null -ne $reportDoc) { $reportDoc.Close(0); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($reportDoc) }
    if ($null -ne $reportWord) { $reportWord.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($reportWord) }
}
