$ErrorActionPreference = 'Stop'
$layoutRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$layoutFile = Join-Path $layoutRoot 'Dokumentasi/Pengkajian-PA/Dokumentasi-Pengkajian-dan-Pengujian-PA.docx'
$layoutOutput = Join-Path $PSScriptRoot 'page-boundaries.json'
$layoutWord = $null
$layoutDoc = $null
try {
    Write-Output 'Starting Word layout inspection.'
    $layoutWord = New-Object -ComObject Word.Application
    $layoutWord.Visible = $false
    $layoutWord.DisplayAlerts = 0
    $layoutDoc = $layoutWord.Documents.Open($layoutFile, $false, $true)
    $layoutDoc.Repaginate()
    $layoutCount = $layoutDoc.ComputeStatistics(2)
    Write-Output ('Pages: ' + $layoutCount)
    $layoutRows = @()
    for ($layoutPage = 1; $layoutPage -le $layoutCount; $layoutPage++) {
        $layoutStart = $layoutDoc.GoTo(1, 1, $layoutPage).Start
        if ($layoutPage -lt $layoutCount) { $layoutEnd = $layoutDoc.GoTo(1, 1, ($layoutPage + 1)).Start } else { $layoutEnd = $layoutDoc.Content.End }
        $layoutText = $layoutDoc.Range($layoutStart,$layoutEnd).Text
        $layoutRows += [pscustomobject]@{page=$layoutPage;start=$layoutStart;end=$layoutEnd;text=$layoutText}
    }
    ConvertTo-Json -InputObject $layoutRows -Depth 3 | Set-Content -LiteralPath $layoutOutput -Encoding utf8
    Write-Output $layoutOutput
    try {
        Add-Type -AssemblyName System.Drawing
        $layoutDoc.ActiveWindow.View.Type = 3
        foreach ($previewPage in @(1,2,4,10,17,20,27)) {
            $previewBits = $layoutDoc.ActiveWindow.Panes.Item(1).Pages.Item($previewPage).EnhMetaFileBits
            $previewStream = New-Object System.IO.MemoryStream(,[byte[]]$previewBits)
            $previewImage = [System.Drawing.Image]::FromStream($previewStream)
            $previewBitmap = New-Object System.Drawing.Bitmap(850,1202)
            $previewGraphics = [System.Drawing.Graphics]::FromImage($previewBitmap)
            $previewGraphics.Clear([System.Drawing.Color]::White)
            $previewGraphics.DrawImage($previewImage,0,0,850,1202)
            $previewBitmap.Save((Join-Path $PSScriptRoot ('preview-' + $previewPage + '.png')),[System.Drawing.Imaging.ImageFormat]::Png)
            $previewGraphics.Dispose(); $previewBitmap.Dispose(); $previewImage.Dispose(); $previewStream.Dispose()
        }
        Write-Output 'Visual previews saved.'
    } catch { Write-Output ('Preview unavailable: ' + $_.Exception.Message) }
} finally {
    if ($null -ne $layoutDoc) { $layoutDoc.Close(0); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($layoutDoc) }
    if ($null -ne $layoutWord) { $layoutWord.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($layoutWord) }
}
