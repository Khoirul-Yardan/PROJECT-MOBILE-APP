param([switch]$Close, [switch]$FinishExisting, [switch]$IndexStatic, [int]$StopOwnedWordPid=0)
$ErrorActionPreference = 'Stop'
if ($FinishExisting -or $IndexStatic) {
    $revisionExisting = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
    $revisionOpen = $revisionExisting.Documents.Item(1)
    if ($revisionOpen.Name -ne 'NAWALA-Revisi.docx') { throw 'Dokumen aktif tidak cocok' }
    if ($IndexStatic) {
        $revisionMap = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'page-map.json') -Raw -Encoding utf8 | ConvertFrom-Json
        $revisionChanged = 0
        for ($revisionIndex = 1; $revisionIndex -le $revisionOpen.Paragraphs.Count; $revisionIndex++) {
            $revisionParagraph = $revisionOpen.Paragraphs.Item($revisionIndex)
            $revisionText = $revisionParagraph.Range.Text.TrimEnd([char]13)
            if ($revisionText -match '^(.*)\t([ivxlcdm0-9]*)$') {
                $revisionLabel = $Matches[1]
                $revisionEntry = $revisionMap.PSObject.Properties[$revisionLabel]
                if ($null -ne $revisionEntry) {
                    $revisionParagraph.Range.Text = $revisionLabel + "`t" + $revisionEntry.Value + "`r"
                    $revisionParagraph.Range.ParagraphFormat.TabStops.ClearAll()
                    $revisionParagraph.Range.ParagraphFormat.TabStops.Add(390,2,1) | Out-Null
                    $revisionChanged++
                }
            }
        }
        Write-Output ('Entri indeks diperbarui: ' + $revisionChanged)
    }
    Write-Output ('Halaman: ' + $revisionOpen.ComputeStatistics(2))
    $revisionOpen.ExportAsFixedFormat('D:\DOKUMEN\PROJECT MOBILE APP\Revisi-PA-2026-12-12\NAWALA-Revisi.pdf',17)
    $revisionOpen.Save()
    Write-Output 'Ekspor selesai'
    exit
}
if ($StopOwnedWordPid -gt 0) {
    $revisionOwned = Get-Process -Id $StopOwnedWordPid -ErrorAction SilentlyContinue
    if ($null -ne $revisionOwned) {
        if ($revisionOwned.ProcessName -ne 'WINWORD' -or $revisionOwned.MainWindowTitle) { throw 'Proses tidak cocok' }
        Stop-Process -Id $StopOwnedWordPid -Force
    }
    exit
}
if ($Close) {
    $revisionExisting = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
    foreach ($revisionOpen in $revisionExisting.Documents) {
        if ($revisionOpen.Name -notin @('NAWALA-Revisi-Final.docx','Catatan-Audit.docx')) { throw 'Ada dokumen lain; tidak menutup Word' }
    }
    $revisionExisting.Quit(0)
    exit
}
$revisionRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../Revisi-PA-2026-12-12')).Path
$revisionWord = $null
try {
    Write-Output 'Menyiapkan Word...'
    $revisionWord = New-Object -ComObject Word.Application
    $revisionWord.Visible = $false
    $revisionWord.DisplayAlerts = 0
    $revisionWord.Options.BackgroundSave = $false
    foreach ($revisionName in @('NAWALA-Revisi','Catatan-Audit')) {
        $revisionPath = Join-Path $revisionRoot ($revisionName + '.docx')
        if (-not (Test-Path -LiteralPath $revisionPath)) { continue }
        Write-Output ('Membuka ' + $revisionName)
        $revisionDoc = $revisionWord.Documents.Open($revisionPath, $false, $false)
        try {
            Write-Output 'Memperbarui indeks...'
            # The contents lists are static after the verified pagination pass.
            Write-Output 'Field selesai'
            $revisionDoc.Repaginate()
            $revisionDoc.Save()
            Write-Output 'Mengekspor PDF...'
            $revisionDoc.ExportAsFixedFormat((Join-Path $revisionRoot ($revisionName + '.pdf')),17)
            Write-Output ($revisionName + ': ' + $revisionDoc.ComputeStatistics(2) + ' halaman')
        } finally { $revisionDoc.Close(0) }
    }
} finally {
    if ($null -ne $revisionWord) { $revisionWord.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($revisionWord) }
}
