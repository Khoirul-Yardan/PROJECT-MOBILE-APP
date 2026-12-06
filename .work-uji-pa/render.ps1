$ErrorActionPreference = 'Stop'
$guideRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$guideInput = Join-Path $guideRoot 'docs/PAKET-UJI-PA/Panduan-Eksperimen-STT-dan-LLM-PA.docx'
$guidePdf = Join-Path $PSScriptRoot 'Panduan-Eksperimen-STT-dan-LLM-PA.pdf'
$guideWord = $null
$guideDoc = $null
try {
    $guideWord = New-Object -ComObject Word.Application
    $guideWord.Visible = $false
    $guideWord.DisplayAlerts = 0
    $guideDoc = $guideWord.Documents.Open($guideInput, $false, $true)
    $guideDoc.Repaginate()
    Write-Output ('Pages: ' + $guideDoc.ComputeStatistics(2))
    $guideDoc.ExportAsFixedFormat($guidePdf, 17)
    Write-Output $guidePdf
} finally {
    if ($null -ne $guideDoc) { $guideDoc.Close(0); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($guideDoc) }
    if ($null -ne $guideWord) { $guideWord.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($guideWord) }
}
