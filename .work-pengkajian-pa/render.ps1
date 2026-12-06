param([switch]$CancelOwnRender)
$ErrorActionPreference = 'Stop'
if ($CancelOwnRender) {
    Add-Type @'
using System;
using System.Text;
using System.Runtime.InteropServices;
public class OwnRenderWindow {
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder text, int count);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
}
'@
    $renderTitle = New-Object Text.StringBuilder 512
    [void][OwnRenderWindow]::GetWindowText([IntPtr]198730, $renderTitle, 512)
    [uint32]$renderPid = 0
    [void][OwnRenderWindow]::GetWindowThreadProcessId([IntPtr]198730, [ref]$renderPid)
    $ownRender = Get-Process -Id 18048 -ErrorAction SilentlyContinue
    if ($null -ne $ownRender -and $renderPid -eq 18048 -and $ownRender.ProcessName -eq 'WINWORD' -and $renderTitle.ToString() -like 'Dialog-Pengkajian-SDKI-dan-Uji-STT-PA.docx*') {
        Stop-Process -Id $ownRender.Id
        Write-Output 'Stopped the Word instance opened for this document render.'
    }
    exit
}
$reviewRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$reviewInput = Join-Path $reviewRoot 'Dokumentasi/Pengkajian-PA/Dialog-Pengkajian-SDKI-dan-Uji-STT-PA.docx'
$reviewPdf = Join-Path $reviewRoot 'Dokumentasi/Pengkajian-PA/Dialog-Pengkajian-SDKI-dan-Uji-STT-PA.pdf'
$reviewWord = $null
$reviewDoc = $null
try {
    $reviewWord = New-Object -ComObject Word.Application
    $reviewWord.Visible = $false
    $reviewWord.DisplayAlerts = 0
    $reviewDoc = $reviewWord.Documents.Open($reviewInput, $false, $true)
    $reviewDoc.Repaginate()
    Write-Output ('Pages: ' + $reviewDoc.ComputeStatistics(2))
    $reviewDoc.ExportAsFixedFormat($reviewPdf, 17)
    Write-Output $reviewPdf
} finally {
    if ($null -ne $reviewDoc) { $reviewDoc.Close(0); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($reviewDoc) }
    if ($null -ne $reviewWord) { $reviewWord.Quit(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($reviewWord) }
}
